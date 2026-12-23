# Warehouse fleet coordination: which local signal prevents congestion?

**Status: unreleased research preprint; no DOI assigned.** Publication-ready manuscript for Warehouse fleet coordination in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

Which local signal prevents congestion?

## Findings

- **Gate passes:** all 144 episodes collision-free; planner evaluations equal
  (2/tick); known smallest-aisle trial (start 0/6) intent collision-free with
  no deadlock/starvation; central reservation matches intent sharing on all
  episodes; reactive deadlock observed on the known trial.
- **Policy comparison (mean over 48 episodes):** `reactive_no_intent` **0.00**
  deliveries, deadlock rate **1.000**, 69.17 blocked moves/tick-starts (see
  report), tail delay 120. `intent_sharing` and `central_reservation` both
  deliver **33.75** (28.12 per 100 ticks), tail delay **8.00**, mean cycle
  **7.04**, deadlock **0.000**, starvation **0.000**, blocked moves **0.00**,
  collisions 0.
- **Known trial (start 0/6):** reactive 0 deliveries / deadlock 1 / tail 120;
  intent and central each 33 deliveries / deadlock 0 / starvation 0 / tail 8 /
  collisions 0.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-warehouse.pdf`, `paper/gnn-domain-warehouse.html` and `paper/receipt.json`.

## Scope and boundary

Release a fleet replay that scales density separately from fleet size. Check whether gains persist when a strong baseline receives the same reservation information.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.
