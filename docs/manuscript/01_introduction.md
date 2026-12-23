# Introduction

Release a fleet replay that scales density separately from fleet size. Check whether gains persist when a strong baseline receives the same reservation information.

This paper reports **Warehouse fleet coordination** in the GNN program's Distributed scheduling track at stage `Explore`. The motivating question is: **Which local signal prevents congestion?** The study tests the comparison "Use a collision-free planner to enforce feasibility. Compare rolling-horizon planning with and without inferred intent at equal compute and communication limits. Measure throughput, tail delay and deadlock rate." in a bounded local design.

**Research questions and contributions.** The pilot builds: - Seven main aisle cells (0–6) with one off-aisle passing bay (cell 7) adjacent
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
  checks, report), deterministic replay manifest. It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor19x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | Which local signal prevents congestion? |
| Field / program | Embodied logistics / Distributed scheduling |
| Mechanism | Infer queue lengths, intended routes and new orders from local occupancy and reservations. Wait, reroute or exchange a reservation. Prefer deliveries with bounded delays and low communication. |
| Comparison | Use a collision-free planner to enforce feasibility. Compare rolling-horizon planning with and without inferred intent at equal compute and communication limits. Measure throughput, tail delay and deadlock rate. |
| Data | Versioned grid, job arrival streams and robot kinematics or timing model. Store planner reservations and an independent feasibility checker. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).
