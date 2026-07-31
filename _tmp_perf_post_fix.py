"""Compare pre-fix (A/B) vs post-fix session (23:07+) auto_slow dumps."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def session_of(mt: datetime) -> str | None:
    if mt.year != 2026 or mt.month != 7 or mt.day != 31:
        return None
    # A ~21:59, B ~22:13, C post-fix ~23:07+
    if mt.hour == 21 and mt.minute >= 55:
        return "A_pre"
    if mt.hour == 22 and mt.minute < 12:
        return "A_pre"
    if mt.hour == 22 and 13 <= mt.minute <= 25:
        return "B_pre"
    if mt.hour == 23 and mt.minute >= 7:
        return "C_post"
    if mt.hour == 23 and mt.minute < 7:
        return None
    return None


def analyze(label: str, paths: list[Path]) -> None:
    print(f"\n======== {label} n={len(paths)} ========")
    if not paths:
        print("(no files)")
        return
    by_name: dict[str, list[float]] = defaultdict(list)
    by_player: dict[int, list[int]] = defaultdict(list)
    cache_hits: Counter = Counter()
    modes: Counter = Counter()
    refresh_reasons: Counter = Counter()
    force_flags: Counter = Counter()
    way_counts: list[int] = []
    top_ns: list[int] = []
    stages: Counter = Counter()
    hand_only: Counter = Counter()
    deduped = 0
    double_ref = 0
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
        mode = None
        top_n = None
        stage = None
        hand = None
        nref = 0
        for x in spans:
            if not isinstance(x, dict):
                continue
            name = str(x.get("name") or "?")
            ms = float(x.get("ms") or 0)
            meta = x.get("meta") if isinstance(x.get("meta"), dict) else {}
            by_name[name].append(ms)
            if name == "way_portfolio_eval":
                cache_hits[str(meta.get("cache_hit"))] += 1
                hand_only[str(meta.get("hand_only"))] += 1
                if meta.get("way_count") is not None:
                    try:
                        way_counts.append(int(meta.get("way_count")))
                    except Exception:
                        pass
                if meta.get("top_n") is not None:
                    try:
                        top_ns.append(int(meta.get("top_n")))
                    except Exception:
                        pass
                if meta.get("game_stage"):
                    stages[str(meta.get("game_stage"))] += 1
                if ms >= port_ms:
                    port_ms = ms
                    cache = meta.get("cache_hit")
                    ways = meta.get("way_count")
                    beh = meta.get("behavior_override")
                    top_n = meta.get("top_n")
                    stage = meta.get("game_stage")
                    hand = meta.get("hand_only")
            if name == "refresh_strategy_context":
                nref += 1
                refresh_reasons[str(meta.get("reason"))] += 1
                force_flags[str(meta.get("force"))] += 1
                modes[str(meta.get("mode"))] += 1
                if meta.get("deduped"):
                    deduped += 1
                if ms >= ref_ms:
                    ref_ms = ms
                    reason = str(meta.get("reason") or "")
                    mode = meta.get("mode")
        if nref >= 2:
            double_ref += 1

        # Also check last_strategy_context_status if present
        st = d.get("last_strategy_context_status") or {}
        if isinstance(st, dict):
            if st.get("deduped"):
                deduped += 1
            if st.get("refresh_mode"):
                modes[f"status:{st.get('refresh_mode')}"] += 1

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
                mode,
                top_n,
                stage,
                hand,
            )
        )

    vals = sorted(r[0] for r in rows)
    print(
        f"trigger ms: n={len(vals)} min={min(vals)} max={max(vals)} "
        f"mean={sum(vals)/len(vals):.0f} median={vals[len(vals)//2]} "
        f"p90={vals[int(len(vals)*0.9)] if len(vals)>1 else vals[0]} "
        f"sum={sum(vals)/1000:.1f}s"
    )
    # distribution buckets
    buckets = [(0, 2000), (2000, 5000), (5000, 10000), (10000, 20000), (20000, 999999)]
    print("buckets:")
    for lo, hi in buckets:
        c = sum(1 for v in vals if lo <= v < hi)
        print(f"  [{lo:>5}-{hi if hi < 999999 else 'inf':>5}) ms: {c}")
    print("by player:")
    for pid, v in sorted(by_player.items()):
        print(
            f"  P{pid}: n={len(v)} min={min(v)} max={max(v)} mean={sum(v)/len(v):.0f}"
        )
    print("cache_hit:", dict(cache_hits))
    print("hand_only meta:", dict(hand_only))
    print("refresh mode:", dict(modes))
    print("force:", dict(force_flags))
    print("refresh reasons (top):")
    for k, c in refresh_reasons.most_common(12):
        print(f"  {c:3d}  {k}")
    if way_counts:
        print(
            f"way_count: min={min(way_counts)} max={max(way_counts)} "
            f"mean={sum(way_counts)/len(way_counts):.1f}"
        )
    if top_ns:
        print(f"top_n meta: {Counter(top_ns)}")
    if stages:
        print(f"game_stage: {dict(stages)}")
    print(f"captures with >=2 refresh spans: {double_ref}/{len(paths)}")
    print(f"deduped markers seen: {deduped}")

    print("span totals:")
    ranked = sorted(
        ((sum(v), len(v), sum(v) / len(v), max(v), k) for k, v in by_name.items()),
        reverse=True,
    )
    for s, n, mean, mx, k in ranked[:12]:
        print(f"  sum={s:9.0f} n={n:2d} mean={mean:8.1f} max={mx:8.1f}  {k}")

    ratios = [r[5] / r[0] for r in rows if r[0] > 0]
    if ratios:
        print(
            f"portfolio/trigger ratio: mean={sum(ratios)/len(ratios):.2f} "
            f"max={max(ratios):.2f}"
        )

    print("timeline worst-first:")
    print("  time     trig  RT     P   refresh  portfolio cache ways topN stage mode reason")
    for r in sorted(rows, reverse=True)[:15]:
        print(
            f"  {r[1]} {r[0]:6d} {r[2]:6} {r[3]:3} {r[4]:8.0f} {r[5]:9.0f} "
            f"{str(r[6]):5} {str(r[7] or ''):>4} {str(r[11] or ''):>4} "
            f"{str(r[12] or ''):5} {str(r[10] or ''):10} {r[9]}"
        )


def main() -> None:
    files = sorted(
        Path(".").glob("Phase0_AI_Baseline_auto_slow_*.json"),
        key=lambda p: p.stat().st_mtime,
    )
    by: dict[str, list[Path]] = defaultdict(list)
    for p in files:
        s = session_of(datetime.fromtimestamp(p.stat().st_mtime))
        if s:
            by[s].append(p)

    for key in ("A_pre", "B_pre", "C_post"):
        analyze(key, by.get(key, []))

    # Head-to-head summary
    print("\n======== HEAD-TO-HEAD SUMMARY ========")
    for key in ("A_pre", "B_pre", "C_post"):
        paths = by.get(key, [])
        if not paths:
            continue
        vals = []
        ports = []
        hits = 0
        nport = 0
        for p in paths:
            m = re.search(r"auto_slow_(\d+)ms", p.name)
            if m:
                vals.append(int(m.group(1)))
            d = json.loads(p.read_text(encoding="utf-8"))
            for x in d.get("last_perf_trace") or []:
                if isinstance(x, dict) and x.get("name") == "way_portfolio_eval":
                    nport += 1
                    ports.append(float(x.get("ms") or 0))
                    if (x.get("meta") or {}).get("cache_hit"):
                        hits += 1
        if not vals:
            continue
        vals_s = sorted(vals)
        pmean = (sum(ports) / len(ports)) if ports else 0.0
        print(
            f"{key}: captures={len(vals)} sum_s={sum(vals)/1000:.1f} "
            f"mean={sum(vals)/len(vals):.0f} max={max(vals)} "
            f"median={vals_s[len(vals_s)//2]} "
            f"portfolio_mean={pmean:.0f} "
            f"cache_hit_rate={hits}/{nport}"
        )


if __name__ == "__main__":
    main()
