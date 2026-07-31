"""Deep dig into 31 Jul auto_slow + why cache never hits after dice."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def main() -> None:
    files = sorted(Path(".").glob("Phase0_AI_Baseline_auto_slow_*.json"), key=lambda p: p.stat().st_mtime)
    tonight = [
        p
        for p in files
        if (mt := datetime.fromtimestamp(p.stat().st_mtime)).year == 2026
        and mt.month == 7
        and mt.day == 31
        and mt.hour >= 1
    ]
    print(f"auto_slow after 01:00: {len(tonight)} files\n")

    cache_hits = Counter()
    reasons = Counter()
    by_player = defaultdict(list)
    force_flags = Counter()

    for p in tonight:
        d = json.loads(p.read_text(encoding="utf-8"))
        name = p.name
        ms_fn = 0
        m = None
        import re as _re

        m = _re.search(r"auto_slow_(\d+)ms_R(\d+)T(\d+)_P(\d+)", name)
        if m:
            ms_fn = int(m.group(1))
            pid = int(m.group(4))
        else:
            pid = None
        by_player[pid].append(ms_fn)

        for x in d.get("last_perf_trace") or []:
            if not isinstance(x, dict):
                continue
            n = str(x.get("name") or "")
            meta = x.get("meta") or {}
            if n == "way_portfolio_eval":
                cache_hits[meta.get("cache_hit")] += 1
                print(
                    f"{name[:55]:55} portfolio={float(x.get('ms') or 0):8.1f} "
                    f"cache={meta.get('cache_hit')} ways={meta.get('way_count')} "
                    f"behavior_override={meta.get('behavior_override')}"
                )
            if n == "refresh_strategy_context":
                reasons[meta.get("reason")] += 1
                force_flags[meta.get("force")] += 1

    print("\ncache_hit counts (auto_slow portfolio spans):", dict(cache_hits))
    print("refresh reasons:", dict(reasons))
    print("force flags:", dict(force_flags))
    print("\nby player trigger ms:")
    for pid, vals in sorted(by_player.items(), key=lambda kv: (kv[0] is None, kv[0])):
        vals = [v for v in vals if v]
        if not vals:
            continue
        print(
            f"  P{pid}: n={len(vals)} min={min(vals)} max={max(vals)} "
            f"mean={sum(vals)/len(vals):.0f}"
        )

    # F9 cache comparison same night
    print("\n--- F9 same night (should be cache-friendly) ---")
    for p in sorted(Path(".").glob("Phase0_AI_Baseline_manual_F9_*.json"), key=lambda x: x.stat().st_mtime):
        mt = datetime.fromtimestamp(p.stat().st_mtime)
        if not (mt.year == 2026 and mt.month == 7 and mt.day == 31 and mt.hour >= 1):
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for x in d.get("last_perf_trace") or []:
            if isinstance(x, dict) and x.get("name") == "way_portfolio_eval":
                meta = x.get("meta") or {}
                print(
                    f"{p.name}: portfolio={float(x.get('ms') or 0):.1f}ms "
                    f"cache_hit={meta.get('cache_hit')} ways={meta.get('way_count')}"
                )

    # 30 Jul F9 baseline for "before/same as" comparison
    ports_30 = []
    for p in Path(".").glob("Phase0_AI_Baseline_manual_F9_*.json"):
        mt = datetime.fromtimestamp(p.stat().st_mtime)
        if not (mt.year == 2026 and mt.month == 7 and mt.day == 30):
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for x in d.get("last_perf_trace") or []:
            if isinstance(x, dict) and x.get("name") == "way_portfolio_eval":
                ports_30.append(float(x.get("ms") or 0))
    if ports_30:
        ports_30.sort()
        print(
            f"\n30 Jul F9 portfolio spans: n={len(ports_30)} "
            f"min={ports_30[0]:.0f} median={ports_30[len(ports_30)//2]:.0f} "
            f"max={ports_30[-1]:.0f} mean={sum(ports_30)/len(ports_30):.0f}"
        )
        # fraction > 2s
        slow = [x for x in ports_30 if x >= 2000]
        print(f"  >=2s: {len(slow)}/{len(ports_30)}")


if __name__ == "__main__":
    main()
