"""CS attribute catalog: attribute, class, example from last occurrence."""
from __future__ import annotations

import csv
import json
from pathlib import Path

CS_PATH = Path("Catan01Aug2026_v1_CS.txt")
OUT_PATH = Path("Catan01Aug2026_v1_CS_attributes.csv")

# Classes match sections in core/strategy_cs_log.build_strategy_cs_row
CLASS = {
    "schema": "meta",
    "ts": "meta",
    "ok": "meta",
    "error": "meta",
    "game_id": "game_context",
    "sequence_number": "game_context",
    "round": "game_context",
    "turn": "game_context",
    "state": "game_context",
    "phase": "game_context",
    "player_id": "player_identity",
    "color": "player_identity",
    "is_human": "player_identity",
    "reason": "sample",
    "sample_kind": "sample",
    "way_id": "strategy",
    "prev_way_id": "strategy",
    "board_way_id": "strategy",
    "preference_level": "strategy",
    "preference_reason": "strategy",
    "turns": "timing",
    "prev_turns": "timing",
    "delta_turns": "timing",
    "abstract_turns": "timing",
    "way_tags": "way_composition",
    "req_cities": "way_composition",
    "req_settles": "way_composition",
    "req_roads": "way_composition",
    "req_dcards": "way_composition",
    "way_lr": "way_composition",
    "way_la": "way_composition",
    "settlements_owned": "player_progress",
    "cities_owned": "player_progress",
    "roads_owned": "player_progress",
    "vp_effective": "player_progress",
    "lr_flag": "player_progress",
    "la_flag": "player_progress",
    "size_longest_route": "player_progress",
    "size_largest_army": "player_progress",
    "number_of_dcards": "player_progress",
    "hand": "resources_dcards",
    "hand_total": "resources_dcards",
    "production_pips": "resources_dcards",
    "trade_rates": "resources_dcards",
    "dcard_summary": "resources_dcards",
    "dcard_played_this_turn": "resources_dcards",
    "lr_holder_id": "specials",
    "la_holder_id": "specials",
    "supporting_action_type": "target_risk_pack",
    "supporting_target_id": "target_risk_pack",
    "rec_target_id": "target_risk_pack",
    "self_eta": "target_risk_pack",
    "risk_level": "target_risk_pack",
    "threat_summary": "target_risk_pack",
    "win_span": "target_risk_pack",
    "priority_score": "target_risk_pack",
    "priority_reason": "target_risk_pack",
}

# Stable order as written in build_strategy_cs_row
ORDER = list(CLASS.keys())


def fmt(v: object) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, dict)):
        s = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    else:
        s = str(v)
    if len(s) > 160:
        s = s[:157] + "..."
    return s


def main() -> None:
    last = None
    for line in CS_PATH.read_text(encoding="utf-8").splitlines():
        if line.startswith("{"):
            last = json.loads(line)
    if last is None:
        raise SystemExit(f"no CS rows in {CS_PATH}")

    extras = [k for k in last.keys() if k not in CLASS]
    all_attrs = ORDER + extras

    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["attribute", "class", "example"])
        w.writeheader()
        for a in all_attrs:
            w.writerow(
                {
                    "attribute": a,
                    "class": CLASS.get(a, "other"),
                    "example": fmt(last.get(a)),
                }
            )

    print(f"wrote {OUT_PATH.resolve()}")
    print(
        f"last occurrence: ts={last.get('ts')} "
        f"R{last.get('round')}T{last.get('turn')} "
        f"P{last.get('player_id')} {last.get('color')} "
        f"reason={last.get('reason')} sample_kind={last.get('sample_kind')}"
    )
    print(f"n_attributes={len(all_attrs)}")
    for a in all_attrs:
        print(f"  {a}\t{CLASS.get(a, 'other')}\t{fmt(last.get(a))}")


if __name__ == "__main__":
    main()
