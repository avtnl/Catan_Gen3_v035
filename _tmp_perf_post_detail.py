"""Detail: post-fix session reasons vs pre."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def is_post(mt: datetime) -> bool:
    return (
        mt.year == 2026
        and mt.month == 7
        and mt.day == 31
        and mt.hour == 23
        and mt.minute >= 7
    )


def is_pre(mt: datetime) -> bool:
    if mt.year != 2026 or mt.month != 7 or mt.day != 31:
        return False
    if mt.hour == 21 and mt.minute >= 55:
        return True
    if mt.hour == 22 and mt.minute <= 25:
        return True
    return False


def by_reason(paths, label):
    print(f"=== {label} by refresh reason ===")
    data = defaultdict(list)
    for p in paths:
        m = re.search(r"auto_slow_(\d+)ms", p.name)
        trig = int(m.group(1)) if m else 0
        d = json.loads(p.read_text(encoding="utf-8"))
        ports = [
            float(y.get("ms") or 0)
            for y in (d.get("last_perf_trace") or [])
            if isinstance(y, dict) and y.get("name") == "way_portfolio_eval"
        ]
        port = max(ports) if ports else 0.0
        for x in d.get("last_perf_trace") or []:
            if not isinstance(x, dict) or x.get("name") != "refresh_strategy_context":
                continue
            meta = x.get("meta") or {}
            reason = str(meta.get("reason") or "?")
            mode = str(meta.get("mode") or "?")
            force = meta.get("force")
            data[reason].append(
                (trig, float(x.get("ms") or 0), port, mode, force, p.name)
            )
    for reason, rows in sorted(data.items(), key=lambda kv: -max(r[1] for r in kv[1])):
        modes = Counter(r[3] for r in rows)
        ports = [r[2] for r in rows]
        refs = [r[1] for r in rows]
        print(
            f"  {reason}: n={len(rows)} modes={dict(modes)} "
            f"ref_mean={sum(refs)/len(refs):.0f} ref_max={max(refs):.0f} "
            f"port_mean={sum(ports)/len(ports):.0f} port_max={max(ports):.0f}"
        )


def main() -> None:
    files = sorted(
        Path(".").glob("Phase0_AI_Baseline_auto_slow_*.json"),
        key=lambda p: p.stat().st_mtime,
    )
    post = [p for p in files if is_post(datetime.fromtimestamp(p.stat().st_mtime))]
    pre = [p for p in files if is_pre(datetime.fromtimestamp(p.stat().st_mtime))]
    print(f"pre={len(pre)} post={len(post)}")
    by_reason(pre, "PRE (A+B before fix)")
    by_reason(post, "POST (C from 23:07)")

    print("\n=== POST TwP-related spans ===")
    for p in post:
        d = json.loads(p.read_text(encoding="utf-8"))
        for x in d.get("last_perf_trace") or []:
            if not isinstance(x, dict) or x.get("name") != "refresh_strategy_context":
                continue
            meta = x.get("meta") or {}
            if "twp" not in str(meta.get("reason") or "").lower():
                continue
            ports = [
                (float(y.get("ms") or 0), y.get("meta") or {})
                for y in (d.get("last_perf_trace") or [])
                if isinstance(y, dict) and y.get("name") == "way_portfolio_eval"
            ]
            print(
                p.name[:58],
                "mode",
                meta.get("mode"),
                "force",
                meta.get("force"),
                "ref",
                round(float(x.get("ms") or 0), 1),
            )
            for ms, m in ports:
                print(
                    "   port",
                    round(ms, 1),
                    "hand_only",
                    m.get("hand_only"),
                    "ways",
                    m.get("way_count"),
                    "top_n",
                    m.get("top_n"),
                    "cache",
                    m.get("cache_hit"),
                )

    print("\n=== PRE TwP support (for contrast) ===")
    for p in pre:
        d = json.loads(p.read_text(encoding="utf-8"))
        for x in d.get("last_perf_trace") or []:
            if not isinstance(x, dict) or x.get("name") != "refresh_strategy_context":
                continue
            meta = x.get("meta") or {}
            if meta.get("reason") != "after_ai_twp_support":
                continue
            ports = [
                float(y.get("ms") or 0)
                for y in (d.get("last_perf_trace") or [])
                if isinstance(y, dict) and y.get("name") == "way_portfolio_eval"
            ]
            print(
                p.name[:58],
                "mode",
                meta.get("mode"),
                "force",
                meta.get("force"),
                "ref",
                round(float(x.get("ms") or 0), 1),
                "port_max",
                round(max(ports) if ports else 0, 1),
            )

    print("\n=== POST worst 6 (detail) ===")
    ranked = sorted(
        post,
        key=lambda x: int(re.search(r"(\d+)ms", x.name).group(1))
        if re.search(r"(\d+)ms", x.name)
        else 0,
        reverse=True,
    )[:6]
    for p in ranked:
        d = json.loads(p.read_text(encoding="utf-8"))
        st = d.get("last_strategy_context_status") or {}
        print(p.name)
        print(
            "  status",
            st.get("refresh_mode"),
            st.get("refresh_mode_detail"),
            "cleared",
            st.get("significance_cleared"),
        )
        for x in d.get("last_perf_trace") or []:
            if not isinstance(x, dict):
                continue
            if float(x.get("ms") or 0) < 5:
                continue
            meta = x.get("meta") or {}
            print(
                f"  {float(x.get('ms') or 0):8.1f} {x.get('name')} "
                f"mode={meta.get('mode')} force={meta.get('force')} "
                f"hand={meta.get('hand_only')} ways={meta.get('way_count')} "
                f"top_n={meta.get('top_n')} stage={meta.get('game_stage')} "
                f"reason={meta.get('reason')} detail={meta.get('mode_detail')}"
            )

    # hand_only share among POST slow captures
    print("\n=== POST mode mix among auto_slow refreshes ===")
    modes = Counter()
    explore_reasons = Counter()
    hand_reasons = Counter()
    for p in post:
        d = json.loads(p.read_text(encoding="utf-8"))
        for x in d.get("last_perf_trace") or []:
            if not isinstance(x, dict) or x.get("name") != "refresh_strategy_context":
                continue
            meta = x.get("meta") or {}
            mode = str(meta.get("mode") or "?")
            modes[mode] += 1
            r = str(meta.get("reason") or "?")
            if mode == "explore":
                explore_reasons[r] += 1
            elif mode == "hand_only":
                hand_reasons[r] += 1
    print("modes", dict(modes))
    print("explore reasons", dict(explore_reasons))
    print("hand_only reasons", dict(hand_reasons))

    # Note selection bias
    print(
        "\nNote: auto_slow only dumps when max span >= threshold (~2s). "
        "Fast L0 hand-only paths that stay under threshold never appear."
    )


if __name__ == "__main__":
    main()
