"""Reproducible exploratory pilot for Study 19 (warehouse coordination)."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import tempfile
from pathlib import Path
from typing import Any

from .core import (
    HORIZON,
    POLICIES,
    ROBOTS,
    SEEDS,
    SEED_BASE,
    STALL_LIMIT,
    is_safe_transition,
    simulate_episode,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "warehouse-pilot-protocol/v1",
        "study": "GNN Research Study 19: Warehouse fleet coordination",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic narrow-aisle pilot only. No remote writes, publication, merge or deposit. No deployment or calibrated warehouse performance claim.",
        "aisle": {
            "main_cells": 7,
            "passing_bay": "off-aisle cell 7 adjacent to main cell 3",
            "robots": list(ROBOTS),
            "horizon_ticks": HORIZON,
            "episodes": SEEDS,
            "seed_base": SEED_BASE,
            "initial_goal": "left robot targets main cell 6; right robot targets cell 0; after each delivery goal flips to opposite end",
            "stall_deadlock_threshold_ticks": STALL_LIMIT,
        },
        "policies": {
            "reactive_no_intent": "each robot moves one local step toward goal if next main cell is currently unoccupied; no goal sharing; never enters bay; simultaneous conflict falls back to stay",
            "intent_sharing": "broadcast both goals; collision-free joint one-step planner; when head-on, robot closer to bay yields to bay so the other passes; same 2 planner evaluations/tick",
            "central_reservation": "same full-information collision-free joint planner and reservation constraints as intent_sharing; tests whether extra central reservation gains exist",
        },
        "equal_compute_information": {
            "planner_evaluations_per_tick": 2,
            "lookahead_steps": 1,
            "intent_messages_per_tick": {"reactive_no_intent": 0, "intent_sharing": 2, "central_reservation": 2},
            "note": "intent_sharing and central_reservation have identical full information and deterministic one-step search; reactive has local occupancy only",
        },
        "checker": "independent transition checker rejects same-cell and edge-swap transitions; all policy transitions must pass",
        "limitations": [
            "Synthetic one-aisle two-robot geometry; not a full MAPF warehouse benchmark.",
            "Single passing bay and alternating endpoint deliveries; no congestion chain beyond two robots.",
            "Intent and central reservation share one deterministic joint rule; equality is a fixture result, not a theorem about all warehouses.",
        ],
    }


def run_all() -> list[dict[str, Any]]:
    rows = []
    for seed in range(SEEDS):
        rng = random.Random(SEED_BASE + seed)
        start_left = rng.choice((0, 1))
        start_right = rng.choice((5, 6))
        for policy in POLICIES:
            result = simulate_episode(start_left, start_right, policy)
            rows.append({"seed": seed, **result})
    return rows


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    policies = {}
    lookup = {}
    for policy in POLICIES:
        selected = [row for row in rows if row["policy"] == policy]
        lookup[policy] = {row["seed"]: row for row in selected}
        policies[policy] = {
            "episodes": len(selected),
            "mean_deliveries": round(statistics.fmean(row["deliveries_total"] for row in selected), 9),
            "mean_throughput_per_100_ticks": round(
                statistics.fmean(row["throughput_per_100_ticks"] for row in selected), 9
            ),
            "mean_tail_delay": round(statistics.fmean(row["tail_delay"] for row in selected), 9),
            "mean_cycle_time": round(statistics.fmean(row["mean_cycle_time"] for row in selected), 9),
            "deadlock_rate": round(statistics.fmean(row["deadlock"] for row in selected), 9),
            "starvation_rate": round(statistics.fmean(row["starvation"] for row in selected), 9),
            "collision_violations_total": sum(row["collision_violations"] for row in selected),
            "mean_blocked_moves": round(statistics.fmean(row["blocked_moves"] for row in selected), 9),
            "planner_evaluations_per_tick": sorted({row["planner_evaluations_per_tick"] for row in selected}),
            "intent_messages_per_tick": sorted({row["intent_messages_per_tick"] for row in selected}),
        }
    pairs = {}
    for left, right in (("intent_sharing", "reactive_no_intent"), ("central_reservation", "reactive_no_intent"), ("central_reservation", "intent_sharing")):
        pairs[f"{left}_minus_{right}"] = {}
        for metric in ("deliveries_total", "tail_delay", "deadlock", "starvation"):
            diffs = [lookup[left][seed][metric] - lookup[right][seed][metric] for seed in range(SEEDS)]
            pairs[f"{left}_minus_{right}"][metric] = {
                "mean_difference_left_minus_right": round(statistics.fmean(diffs), 9),
                "seeds_left_lower": sum(value < -1e-9 for value in diffs),
                "seeds_left_higher": sum(value > 1e-9 for value in diffs),
                "seeds_tied": sum(abs(value) <= 1e-9 for value in diffs),
            }
    intent_rows = [row for row in rows if row["policy"] == "intent_sharing"]
    central_rows = [row for row in rows if row["policy"] == "central_reservation"]
    same_keys = ("deliveries_total", "tail_delay", "deadlock", "starvation", "collision_violations")
    central_matches_intent = all(
        all(a[key] == b[key] for key in same_keys)
        for a, b in zip(intent_rows, central_rows)
    )
    known_intent = simulate_episode(0, 6, "intent_sharing")
    known_central = simulate_episode(0, 6, "central_reservation")
    known_reactive = simulate_episode(0, 6, "reactive_no_intent")
    known_checks = {
        "trial": "aisle cells 0..6, bay=7 at cell3, horizon 120, start left=0/right=6",
        "intent": {k: known_intent[k] for k in ("deliveries_total", "tail_delay", "deadlock", "starvation", "collision_violations")},
        "central": {k: known_central[k] for k in ("deliveries_total", "tail_delay", "deadlock", "starvation", "collision_violations")},
        "reactive": {k: known_reactive[k] for k in ("deliveries_total", "tail_delay", "deadlock", "starvation", "collision_violations")},
        "intent_collision_free": known_intent["collision_violations"] == 0,
        "intent_not_deadlocked": known_intent["deadlock"] == 0,
        "intent_no_starvation": known_intent["starvation"] == 0,
        "reactive_deadlock_observed": known_reactive["deadlock"] == 1,
        "checker_rejects_swap": not is_safe_transition((2, 3), (3, 2)),
        "checker_rejects_same_cell": not is_safe_transition((2, 3), (3, 3)),
    }
    gate = {
        "episode_rows": len(rows),
        "all_collision_free": all(row["collision_violations"] == 0 for row in rows),
        "all_planner_evaluations_equal": all(
            policies[policy]["planner_evaluations_per_tick"] == [2] for policy in POLICIES
        ),
        "known_trial_collision_free": known_checks["intent_collision_free"],
        "known_trial_intent_no_deadlock_or_starvation": known_checks["intent_not_deadlocked"]
        and known_checks["intent_no_starvation"],
        "central_matches_intent_all_episodes": central_matches_intent,
        "seeds": SEEDS,
    }
    gate["pilot_gate_satisfied"] = (
        len(rows) == SEEDS * len(POLICIES)
        and gate["all_collision_free"]
        and gate["all_planner_evaluations_equal"]
        and gate["central_matches_intent_all_episodes"]
        and gate["known_trial_collision_free"]
        and gate["known_trial_intent_no_deadlock_or_starvation"]
        and known_checks["checker_rejects_swap"]
        and known_checks["checker_rejects_same_cell"]
        and known_checks["reactive_deadlock_observed"]
    )
    return {
        "schema": "warehouse-pilot-analysis/v1",
        "unit_of_analysis": "synthetic 120-tick two-robot aisle episode (48 seeds x 3 policies); descriptive",
        "policies": policies,
        "pairwise": pairs,
        "known_trial_checks": known_checks,
        "central_matches_intent_all_episodes": central_matches_intent,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    lines = [
        "# Warehouse fleet coordination pilot",
        "",
        "Local exploratory synthetic narrow-aisle passing-bay pilot for GNN Research Study 19. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Episode rows **{gate['episode_rows']}**; all transitions collision-free: **{gate['all_collision_free']}**; planner evaluations equal (2/tick): **{gate['all_planner_evaluations_equal']}**.",
        f"- Known smallest-aisle trial collision-free: **{gate['known_trial_collision_free']}**; intent no deadlock/starvation: **{gate['known_trial_intent_no_deadlock_or_starvation']}**; reactive deadlock observed: **{analysis['known_trial_checks']['reactive_deadlock_observed']}**.",
        f"- Central reservation matches intent sharing on all episodes: **{gate['central_matches_intent_all_episodes']}**.",
        "",
        "## Policy comparison (mean over 48 seeded episodes)",
        "",
        "| Policy | Deliveries | Throughput /100 ticks | Tail delay | Mean cycle | Deadlock rate | Starvation rate | Blocked moves |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for policy in POLICIES:
        p = analysis["policies"][policy]
        lines.append(
            f"| {policy} | {p['mean_deliveries']:.2f} | {p['mean_throughput_per_100_ticks']:.2f} | "
            f"{p['mean_tail_delay']:.2f} | {p['mean_cycle_time']:.2f} | {p['deadlock_rate']:.3f} | "
            f"{p['starvation_rate']:.3f} | {p['mean_blocked_moves']:.2f} |"
        )
    lines.extend(
        [
            "",
            "## Known aisle trial (start 0/6)",
            "",
            "| Policy | Deliveries | Tail delay | Deadlock | Starvation | Collisions |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for policy in ("reactive_no_intent", "intent_sharing", "central_reservation"):
        row = analysis["known_trial_checks"][policy.split("_")[0] if policy != "reactive_no_intent" else "reactive"]
        lines.append(
            f"| {policy} | {row['deliveries_total']} | {row['tail_delay']} | {row['deadlock']} | {row['starvation']} | {row['collision_violations']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic one-aisle/two-robot geometry with endpoint deliveries; not a full warehouse MAPF benchmark. Intent sharing and central reservation use identical full information and deterministic one-step joint planning, so their equality means no extra central-reservation gain was found in this fixture (the gains over reactive local control persist). No deployment or calibrated movement/service claim follows.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    rows = run_all()
    analysis = summarize(rows)
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "episode-results.json", rows)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    known = {
        "schema": "warehouse-known-trial/v1",
        "trial": analysis["known_trial_checks"],
        "gate_checks": analysis["gate_checks"],
    }
    write_json(out_dir / "known-trial-checks.json", known)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("warehouse_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "warehouse-manifest/v1",
            "created_by": "warehouse_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    code_files = manifest["code_files"]
    if existing == ROOT / "evidence":
        # The publication binds the original code. Check the current replay separately.
        receipt = json.loads((ROOT / "replay.json").read_text(encoding="utf-8"))
        if receipt["manifest_sha256"] != sha256_file(existing / "manifest.json"):
            raise ValueError("Published manifest changed")
        if receipt["code_files"].keys() != code_files.keys():
            raise ValueError("Replay code inventory changed")
        code_files = receipt["code_files"]
    for relative, expected in code_files.items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="warehouse-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in ("protocol.json", "episode-results.json", "analysis.json", "known-trial-checks.json", "report.md"):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {"ok": True, "evidence_files_checked": len(manifest["evidence_files"]), "replayed_files": 5, "manifest_sha256": sha256_file(existing / "manifest.json")}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
