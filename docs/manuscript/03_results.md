# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic narrow-aisle passing-bay pilot for GNN Research Study 19. No remote write or public release occurred.

## Gate checks

- Episode rows **144**; all transitions collision-free: **True**; planner evaluations equal (2/tick): **True**.
- Known smallest-aisle trial collision-free: **True**; intent no deadlock/starvation: **True**; reactive deadlock observed: **True**.
- Central reservation matches intent sharing on all episodes: **True**.

## Policy comparison (mean over 48 seeded episodes)

| Policy | Deliveries | Throughput /100 ticks | Tail delay | Mean cycle | Deadlock rate | Starvation rate | Blocked moves |
|---|---:|---:|---:|---:|---:|---:|---:|
| reactive_no_intent | 0.00 | 0.00 | 120.00 | 120.00 | 1.000 | 0.000 | 69.17 |
| intent_sharing | 33.75 | 28.12 | 8.00 | 7.04 | 0.000 | 0.000 | 0.00 |
| central_reservation | 33.75 | 28.12 | 8.00 | 7.04 | 0.000 | 0.000 | 0.00 |

## Known aisle trial (start 0/6)

| Policy | Deliveries | Tail delay | Deadlock | Starvation | Collisions |
|---|---:|---:|---:|---:|---:|
| reactive_no_intent | 0 | 120 | 1 | 0 | 0 |
| intent_sharing | 33 | 8 | 0 | 0 | 0 |
| central_reservation | 33 | 8 | 0 | 0 | 0 |

## Interpretation boundary

Synthetic one-aisle/two-robot geometry with endpoint deliveries; not a full warehouse MAPF benchmark. Intent sharing and central reservation use identical full information and deterministic one-step joint planning, so their equality means no extra central-reservation gain was found in this fixture (the gains over reactive local control persist). No deployment or calibrated movement/service claim follows.
