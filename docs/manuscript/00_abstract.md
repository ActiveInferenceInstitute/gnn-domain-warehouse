# Abstract

**Context.** Warehouse fleet coordination: which local signal prevents congestion? This study addresses **Which local signal prevents congestion?** within the Active Inference Institute GNN program, field: Embodied logistics.

**Approach.** - Seven main aisle cells (0–6) with one off-aisle passing bay (cell 7) adjacent
  to main cell 3. Two robots start at left/right ends and alternate endpoint
  deliveries (goal flips after each delivery) over a 120-tick horizon.
- 48 seeded episodes × 3 policies = **144 episode rows**. Same planner budget
  (2 joint evaluations/tick, 1-step lookahead) across policies:
  - `reactive_no_intent`: local occupancy only, moves one cell toward goal if
    free, never enters the bay; conflict → stay.
  - `intent_sharing`: broadcasts both goals, collision-free joint one-step
    planner; on head-on conflict the robot closer to the bay yields into it so
    the other passes.
  - `central_reservation`: identical full-information collision-free joint
    planner and reservation constraints as intent sharing.
- Independent transition checker rejects same-cell and edge-swap transitions.
- 7 tests, 5 evidence files (protocol, episode results, analysis, known-trial
  checks, report), deterministic replay manifest.

**Findings.** - **Gate passes:** all 144 episodes collision-free; planner evaluations equal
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

**Scope.** Synthetic one-aisle/two-robot geometry with endpoint deliveries; not a full
warehouse MAPF benchmark. Intent sharing and central reservation use identical
full information and deterministic one-step joint planning, so their equality
means no extra central-reservation gain was found in this fixture (the gains
over reactive local control persist). No deployment or calibrated
movement/service claim follows. See docs/review.md (`docs/review.md`).

**Outlook.** The verified pilot and manuscript provide a reproducible baseline for follow-up analyses under the stated gate and release boundary. See [@fig:design], [@fig:results], [@fig:sensitivity] and [@fig:checks].

**Keywords:** embodied logistics; paired simulation; evidence registry; reproducibility
