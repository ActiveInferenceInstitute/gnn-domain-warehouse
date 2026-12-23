# Protocol, review and gate disposition

- **Question:** Does intent sharing or central reservation avoid deadlock in a
  narrow aisle when equal compute is provided?
- **Pinned synthetic protocol:** main cells 0–6, passing bay 7 adjacent to cell
  3, two robots alternating endpoint goals over 120 ticks, 48 seeded episodes ×
  3 policies (144 rows). Policies: reactive local occupancy (no bay), intent
  sharing with joint one-step collision-free planner (bay yielding), central
  reservation with identical full information/planner. Independent transition
  checker forbids same-cell and edge-swap collisions; 2 planner evaluations per
  tick for every policy.
- **Gate satisfied locally:** all episodes collision-free; equal planner
  evaluations; known smallest-aisle trial intent collision-free with no
  deadlock/starvation; central matches intent on all episodes; reactive
  deadlock observed; deterministic replay.
- **Findings:** reactive local policy deadlocks (0 deliveries, deadlock rate
  1.0, tail 120); intent sharing and central reservation both achieve 33.75
  mean deliveries, 8.00 tail delay, zero deadlock/starvation/collisions. Because
  the two full-information policies share the same planner, equality is a
  fixture result, not evidence that central reservation never adds value.
- **Out of scope:** full warehouse MAPF benchmarks, multi-robot congestion,
  stochastic travel/dropoff, asymmetric information, communication loss,
  different planner budgets and calibrated service times.
- **Boundary:** synthetic protocol only; no remote/public/archive action; prior
  receipts preserved.
