# Discussion

## What the evidence supports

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

The comparison is bounded by the recorded gate and release boundary: Release a fleet replay that scales density separately from fleet size. Check whether gains persist when a strong baseline receives the same reservation information.

## Relation to prior work and program context

The anchors recorded for this study @anchor19x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic one-aisle/two-robot geometry with endpoint deliveries; not a full
warehouse MAPF benchmark. Intent sharing and central reservation use identical
full information and deterministic one-step joint planning, so their equality
means no extra central-reservation gain was found in this fixture (the gains
over reactive local control persist). No deployment or calibrated
movement/service claim follows. See docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Build a narrow aisle and two robots, then multiple workstations and rolling pickup orders. Treat a feasible route and an informative coordination message as separate decisions. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Warehouse fleet coordination is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
