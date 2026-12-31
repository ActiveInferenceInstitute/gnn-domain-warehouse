# Warehouse fleet coordination: which local signal prevents congestion?

[Read the paper](paper/gnn-domain-warehouse.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-warehouse/tree/v2026.12.23)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25580579](https://doi.org/10.5281/zenodo.25580579) · [Concept DOI 10.5281/zenodo.25580578](https://doi.org/10.5281/zenodo.25580578) · [Zenodo record 25580579](https://zenodo.org/records/25580579) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.warehouse-fleet-coordination-congestion) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-warehouse/releases/tag/v2026.12.23) · [Offline HTML](paper/gnn-domain-warehouse.html) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-warehouse/tree/main)

**Status: published research preprint; DOI [10.5281/zenodo.25580579](https://doi.org/10.5281/zenodo.25580579) · Source release [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-warehouse/tree/v2026.12.23).** Publication-ready manuscript for Warehouse fleet coordination in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

Which local signal prevents congestion?

## Findings

- **Gate passes:** all 144 episodes collision-free; two robot plans per tick; known smallest-aisle trial (start 0/6) intent collision-free with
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

The historical field `planner_evaluations_per_tick` counts per-robot plans.
The reactive planner evaluates one joint candidate at the initial (0, 6)
position while the two joint planners each evaluate four. Equal robot counts
therefore give no evidence of equal computational cost. Pass a `Counter`
as `counts` to `planned_moves` to inspect both counts.

### Replay after the pilot gate correction

The published manifest and its source hashes describe the original release.
`replay.json` binds that manifest to the current source hashes. Run
`sh run.sh evidence` to check both bindings and `sh run.sh verify` to regenerate
the pilot in a temporary directory and compare the outputs byte for byte.
To reproduce the receipt, use the `code_files` from a fresh
`python -m warehouse_study.study run --out NEW_DIRECTORY` manifest and the SHA-256
of the published `evidence/manifest.json`. Confirm all evidence hashes match
before updating the replay receipt.
