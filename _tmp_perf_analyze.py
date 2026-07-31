"""Analyze 31 Jul ~01:00 Phase0 auto_slow performance captures."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def main() -> None:
    files = sorted(Path(".").glob("Phase0_AI_Baseline_auto_slow_*.json"), key=lambda p: p.stat().st_mtime)
    tonight = []
    for p in files:
        mt = datetime.fromtimestamp(p.stat().st_mtime)
        if mt.year == 2026 and mt.month == 7 and mt.day == 31 and mt.hour >= 1:
            tonight.append(p)

    print(f"=== AUTO SLOW CAPTURES 31 Jul after 01:00 ({len(tonight)} files) ===\n")

    all_spans = []
    by_name: dict[str, list[float]] = defaultdict(list)
    totals = []

    for p in tonight:
        m = re.search(r"auto_slow_(\d+)ms_R(\d+)T(\d+)_P(\d+)", p.name)
        ms_fn = int(m.group(1)) if m else None
        rnd = int(m.group(2)) if m else None
        turn = int(m.group(3)) if m else None
        pid = int(m.group(4)) if m else None
        data = json.loads(p.read_text(encoding="utf-8"))

        perf = data.get("last_perf_trace")
        if perf is None:
            for k in ("perf_trace", "performance", "last_performance"):
                if k in data:
                    perf = data[k]
                    break
        if perf is None and isinstance(data.get("meta"), dict):
            perf = data["meta"].get("last_perf_trace") or data["meta"].get("perf")

        spans = []
        total = None
        if isinstance(perf, list):
            spans = [x for x in perf if isinstance(x, dict)]
            total = sum(float(x.get("ms") or x.get("duration_ms") or 0) for x in spans)
        elif isinstance(perf, dict):
            spans = perf.get("spans") or perf.get("items") or perf.get("trace") or []
            if not isinstance(spans, list):
                spans = []
            total = float(perf.get("total_ms") or 0) or sum(
                float(x.get("ms") or 0) for x in spans if isinstance(x, dict)
            )

        # Top spans for this capture
        top = []
        for x in spans:
            if not isinstance(x, dict):
                continue
            name = str(x.get("name") or x.get("span") or x.get("label") or "?")
            ms = float(x.get("ms") or x.get("duration_ms") or 0)
            by_name[name].append(ms)
            top.append((ms, name, x.get("meta") or x.get("detail") or {}))
        top.sort(reverse=True)

        totals.append(ms_fn or total or 0)
        print(
            f"R{rnd}T{turn} P{pid}: {ms_fn} ms  "
            f"(json spans sum={None if total is None else round(total,1)} n={len(spans)})"
        )
        for ms, name, meta in top[:8]:
            meta_s = ""
            if isinstance(meta, dict) and meta:
                # compact
                parts = []
                for k in list(meta.keys())[:4]:
                    parts.append(f"{k}={meta[k]}")
                meta_s = " | " + ", ".join(parts)
            print(f"    {ms:8.1f} ms  {name}{meta_s}")
        print()

    if totals:
        vals = [float(v) for v in totals if v]
        print("--- session aggregate (filename trigger ms) ---")
        print(f"n={len(vals)} min={min(vals):.0f} max={max(vals):.0f} "
              f"mean={sum(vals)/len(vals):.0f} median={sorted(vals)[len(vals)//2]:.0f}")
        print(f"sum of captured slow turns ≈ {sum(vals)/1000:.1f} s")
        print()

    if by_name:
        print("--- span name totals (sum across captures) ---")
        ranked = sorted(
            ((sum(v), len(v), sum(v) / len(v), max(v), k) for k, v in by_name.items()),
            reverse=True,
        )
        for s, n, mean, mx, k in ranked[:25]:
            print(f"  sum={s:9.0f} n={n:2d} mean={mean:8.1f} max={mx:8.1f}  {k}")

    # Manual F9 for comparison
    manuals = sorted(Path(".").glob("Phase0_AI_Baseline_manual_F9_*.json"), key=lambda p: p.stat().st_mtime)
    man_tonight = []
    for p in manuals:
        mt = datetime.fromtimestamp(p.stat().st_mtime)
        if mt.year == 2026 and mt.month == 7 and mt.day == 31 and mt.hour >= 1:
            man_tonight.append(p)
    print(f"\n=== MANUAL F9 same session ({len(man_tonight)}) ===")
    for p in man_tonight:
        data = json.loads(p.read_text(encoding="utf-8"))
        perf = data.get("last_perf_trace")
        print(p.name)
        if isinstance(perf, list):
            top = sorted(
                [(float(x.get("ms") or 0), str(x.get("name") or "?")) for x in perf if isinstance(x, dict)],
                reverse=True,
            )[:10]
            for ms, name in top:
                print(f"    {ms:8.1f} ms  {name}")
        else:
            # show if auto_slow threshold info exists
            for k in ("auto_slow_ms", "slow_threshold_ms", "pipeline_ms", "ai_pipeline_ms"):
                if k in data:
                    print(f"  {k}={data[k]}")
            # peek nested
            keys = list(data.keys())
            print("  top keys:", keys[:20])


if __name__ == "__main__":
    main()
