"""Analyze Jul 31 sessions A (~21:59) and B (~22:13) auto_slow dumps."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def session_of(mt: datetime) -> str | None:
    if mt.year != 2026 or mt.month != 7 or mt.day != 31:
        return None
    if mt.hour == 21 and mt.minute >= 55:
        return "A"
    if mt.hour == 22 and mt.minute < 12:
        return "A"
    if mt.hour == 22 and 13 <= mt.minute <= 25:
        return "B"
    return None


def main() -> None:
    files = sorted(
        Path(".").glob("Phase0_AI_Baseline_auto_slow_*.json"),
        key=lambda p: p.stat().st_mtime,
    )
    by_sess: dict[str, list[Path]] = {"A": [], "B": []}
    for p in files:
        s = session_of(datetime.fromtimestamp(p.stat().st_mtime))
        if s:
            by_sess[s].append(p)

    for sess, paths in by_sess.items():
        print(f"\n======== SESSION {sess} n={len(paths)} ========")
        by_name: dict[str, list[float]] = defaultdict(list)
        by_player: dict[int, list[int]] = defaultdict(list)
        cache_hits: Counter = Counter()
        refresh_reasons: Counter = Counter()
        force_flags: Counter = Counter()
        way_counts: list[int] = []
        beh_override: Counter = Counter()
        rows = []
        for p in paths:
            m = re.search(r"auto_slow_(\d+)ms_R(\d+)T(\d+)_P(\d+)", p.name)
            if not m:
                continue
            ms_fn, rnd, turn, pid = map(int, m.groups())
            by_player[pid].append(ms_fn)
            d = json.loads(p.read_text(encoding="utf-8"))
            spans = d.get("last_perf_trace") or []
            if not isinstance(spans, list):
                spans = []
            port_ms = 0.0
            ref_ms = 0.0
            reason = ""
            cache = None
            ways = None
            beh = None
            for x in spans:
                if not isinstance(x, dict):
                    continue
                name = str(x.get("name") or "?")
                ms = float(x.get("ms") or 0)
                meta = x.get("meta") if isinstance(x.get("meta"), dict) else {}
                by_name[name].append(ms)
                if name == "way_portfolio_eval":
                    cache_hits[str(meta.get("cache_hit"))] += 1
                    if meta.get("way_count") is not None:
                        try:
                            way_counts.append(int(meta.get("way_count")))
                        except Exception:
                            pass
                    beh_override[str(meta.get("behavior_override"))] += 1
                    if ms > port_ms:
                        port_ms = ms
                        cache = meta.get("cache_hit")
                        ways = meta.get("way_count")
                        beh = meta.get("behavior_override")
                if name == "refresh_strategy_context":
                    refresh_reasons[str(meta.get("reason"))] += 1
                    force_flags[str(meta.get("force"))] += 1
                    if ms > ref_ms:
                        ref_ms = ms
                        reason = str(meta.get("reason") or "")
            mt = datetime.fromtimestamp(p.stat().st_mtime).strftime("%H:%M:%S")
            rows.append(
                (
                    ms_fn,
                    mt,
                    f"R{rnd}T{turn}",
                    f"P{pid}",
                    ref_ms,
                    port_ms,
                    cache,
                    ways,
                    beh,
                    reason,
                )
            )

        vals = [r[0] for r in rows]
        if not vals:
            print("no parsed rows")
            continue
        vals_s = sorted(vals)
        print(
            f"trigger ms: n={len(vals)} min={min(vals)} max={max(vals)} "
            f"mean={sum(vals)/len(vals):.0f} median={vals_s[len(vals_s)//2]} "
            f"sum={sum(vals)/1000:.1f}s"
        )
        print("by player:")
        for pid, v in sorted(by_player.items()):
            print(
                f"  P{pid}: n={len(v)} min={min(v)} max={max(v)} mean={sum(v)/len(v):.0f}"
            )
        print("cache_hit:", dict(cache_hits))
        print("behavior_override:", dict(beh_override))
        print("force:", dict(force_flags))
        print("refresh reasons:", dict(refresh_reasons))
        if way_counts:
            print(
                f"way_count: min={min(way_counts)} max={max(way_counts)} "
                f"mean={sum(way_counts)/len(way_counts):.1f}"
            )
        print("span totals (sum / n / mean / max):")
        ranked = sorted(
            (
                (sum(v), len(v), sum(v) / len(v), max(v), k)
                for k, v in by_name.items()
            ),
            reverse=True,
        )
        for s, n, mean, mx, k in ranked[:15]:
            print(f"  sum={s:9.0f} n={n:2d} mean={mean:8.1f} max={mx:8.1f}  {k}")

        print("timeline (worst first, then chrono):")
        print("  time     trig  RT     P   refresh  portfolio cache ways beh reason")
        for r in sorted(rows, reverse=True)[:12]:
            print(
                f"  {r[1]} {r[0]:6d} {r[2]:6} {r[3]:3} {r[4]:8.0f} {r[5]:9.0f} "
                f"{str(r[6]):5} {str(r[7] or ''):>4} {str(r[8]):5} {r[9]}"
            )

        # portfolio share of trigger
        ratios = [r[5] / r[0] for r in rows if r[0] > 0]
        if ratios:
            print(
                f"portfolio/trigger ratio: mean={sum(ratios)/len(ratios):.2f} "
                f"max={max(ratios):.2f}"
            )
        # double-refresh detection
        double_ref = 0
        for p in paths:
            d = json.loads(p.read_text(encoding="utf-8"))
            spans = d.get("last_perf_trace") or []
            nref = sum(
                1
                for x in spans
                if isinstance(x, dict) and x.get("name") == "refresh_strategy_context"
            )
            if nref >= 2:
                double_ref += 1
        print(f"captures with >=2 refresh_strategy_context spans: {double_ref}/{len(paths)}")

    # Deep dive worst files
    print("\n======== WORST CAPTURE DETAILS ========")
    worst = []
    for s, paths in by_sess.items():
        for p in paths:
            m = re.search(r"auto_slow_(\d+)ms", p.name)
            if m:
                worst.append((int(m.group(1)), s, p))
    worst.sort(reverse=True)
    for ms_fn, s, p in worst[:6]:
        d = json.loads(p.read_text(encoding="utf-8"))
        spans = d.get("last_perf_trace") or []
        print(f"\n--- S{s} {p.name} ---")
        for x in spans:
            if not isinstance(x, dict):
                continue
            ms = float(x.get("ms") or 0)
            if ms < 5:
                continue
            meta = x.get("meta") if isinstance(x.get("meta"), dict) else {}
            print(f"  {ms:8.1f}  {x.get('name')}")
            for k in (
                "reason",
                "force",
                "cache_hit",
                "way_count",
                "behavior_override",
                "mode",
                "player_id",
                "n_candidates",
                "stage",
                "skip",
                "cache_key_hint",
            ):
                if k in meta:
                    print(f"      {k}={meta[k]}")
            # dump other short scalar meta
            for k, v in meta.items():
                if k in (
                    "reason",
                    "force",
                    "cache_hit",
                    "way_count",
                    "behavior_override",
                    "mode",
                    "player_id",
                    "n_candidates",
                    "stage",
                    "skip",
                    "cache_key_hint",
                ):
                    continue
                if isinstance(v, (int, float, bool, str)) and len(str(v)) < 80:
                    print(f"      {k}={v}")


if __name__ == "__main__":
    main()
