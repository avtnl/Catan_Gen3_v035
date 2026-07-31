"""Build rounds x players CSV: sticky@node (way_id) from CS log session 23:07+."""
from __future__ import annotations

import csv
import json
from pathlib import Path

CS_PATH = Path("Catan01Aug2026_v1_CS.txt")
OUT_PATH = Path("Catan01Aug2026_v1_sticky_way_by_round_23_07.csv")
SESSION_START = "2026-07-31T23:07"

COLORS = {1: "Blue", 2: "Red", 3: "White", 4: "Orange"}


def action_letter(action_type: object) -> str:
    a = str(action_type or "").lower()
    if "city" in a:
        return "C"
    if "sett" in a:
        return "S"
    if "road" in a:
        return "R"
    if a and a not in ("none", "null"):
        return "T"
    return "S"


def format_cell(o: dict | None) -> str:
    if not o:
        return ""
    way = o.get("way_id")
    if way is None:
        way = o.get("board_way_id")
    tid = o.get("supporting_target_id")
    if tid is None:
        tid = o.get("rec_target_id")
    letter = action_letter(o.get("supporting_action_type"))
    if tid is not None and way is not None:
        return f"{letter}@{int(tid)} ({int(way)})"
    if tid is not None:
        return f"{letter}@{int(tid)}"
    if way is not None:
        return f"- ({int(way)})"
    return ""


def main() -> None:
    samples: list[dict] = []
    for line in CS_PATH.read_text(encoding="utf-8").splitlines():
        if not line.startswith("{"):
            continue
        o = json.loads(line)
        if str(o.get("ts") or "") < SESSION_START:
            continue
        samples.append(o)

    # Per (round, player): best sample (prefer sticky target, then end_turn, then latest)
    by_rp: dict[tuple[int, int], tuple[int, dict]] = {}
    for o in samples:
        rnd = o.get("round")
        pid = o.get("player_id")
        if rnd is None or pid is None:
            continue
        key = (int(rnd), int(pid))
        score = 0
        if o.get("supporting_target_id") is not None or o.get("rec_target_id") is not None:
            score += 2
        if o.get("sample_kind") == "end_turn":
            score += 1
        prev = by_rp.get(key)
        if prev is None:
            by_rp[key] = (score, o)
            continue
        prev_score, prev_o = prev
        if score > prev_score or (
            score == prev_score and str(o.get("ts") or "") >= str(prev_o.get("ts") or "")
        ):
            by_rp[key] = (score, o)

    pids = sorted({k[1] for k in by_rp} or [1, 2, 3, 4])
    max_r = max((k[0] for k in by_rp), default=0)
    rounds = list(range(1, max_r + 1)) if max_r else []

    cols = ["Round"] + [f"P{p}_{COLORS.get(p, str(p))}" for p in pids]
    last: dict[int, str] = {p: "" for p in pids}
    rows: list[dict[str, object]] = []
    for r in rounds:
        row: dict[str, object] = {"Round": r}
        for p in pids:
            col = f"P{p}_{COLORS.get(p, str(p))}"
            key = (r, p)
            if key in by_rp:
                cell = format_cell(by_rp[key][1])
                if cell:
                    last[p] = cell
            row[col] = last[p]
        rows.append(row)

    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    print(f"wrote {OUT_PATH.resolve()}")
    print(f"session_start>={SESSION_START} samples={len(samples)} rounds={rounds}")
    print("header:", ",".join(cols))
    for row in rows:
        print(",".join(str(row[c]) for c in cols))


if __name__ == "__main__":
    main()
