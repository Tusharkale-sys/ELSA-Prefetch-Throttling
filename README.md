# ELSA: Action-Space Completeness for SARSA Prefetch Throttling in Resource-Constrained Processors

Artifact for the ACM TECS manuscript by Tushar Dhananjay Kale and Soma N. Ghosh.
Release identifier: `v2.0-tecs-submission`.

## Main numerical results

On Broad24, relative to A1 (unthrottled), OLD4 achieves +3.7785% geometric-mean IPC and -7.9167% geometric-mean DRAM completed transactions; NEW5 achieves +4.0955% IPC and -9.6834% DRAM transactions. NEW5 versus OLD4 is +0.3054% IPC. These are workload-paired aggregates, not universal improvements. Historical E32/128 OLD4/NEW5 pairs are retained separately and excluded from the five-action comparison.

The corrected-initialization follow-up B1 is +0.42051% NEW5/OLD4. In E1-A the NEW5/OLD4 gain is +0.42051%, +0.14084%, +0.04788% at 400, 800, 1600 MT/s. In E2 (joint constrained architecture) it is +0.68148%. These comparisons do not establish an isolated causal effect of an individual architecture parameter. The retrospective best fixed-cap oracle is not an online policy.

## Evidence and reproduction

- `results/final617/`: five separate campaigns, 617 archived records; historical reported IPC precision preserved.
- `results/followup/`: 600 logical cells, 544 distinct completed executions and 56 reuse references. E1-A has 288 cells (240 new, 48 reused); E2 has 192 new cells.
- `results/followup/NEW5_action_histograms.csv`: 96 logical histograms, four zero-epoch OFF shares are undefined (`NA`).
- `hardware/evidence_v2/`: B3/H7 FPGA reports and H7C historical replay evidence. H7 achieved 33.8765 MHz against a 100 MHz tool constraint. H7C covers 256 replay epochs with zero observed mismatches; this is not exhaustive formal equivalence. No ASIC, integrated critical-path, power or energy measurements are claimed.
- `src/variants/`: exact C1 source, B2 and E2 architecture headers and recorded provenance. The C1 intervention changes the initial action index, not the initial physical cap.

From a fresh clone, run these numerical-only commands with Python 3.14.7 (the interpreter used for the frozen statistics):

```sh
python3 -B scripts/analysis/reproduce_elsa_v2.py
python3 -B scripts/analysis/reproduce_historical_statistics.py
```

Both scripts use the standard library. Verify the release file inventory with `shasum -a 256 -c V2_SHA256SUMS.txt` from the repository root. The earlier checksum files retain their historical scope. The first reproduces the principal point estimates and an independent statistical cross-check; the second reproduces historical E1-A/E2 uncertainty intervals and tie conventions. See `results/paper_tables/MAPPING.md`. No new simulator execution or synthesis is required for these checks.

For simulator inputs and provenance see `docs/V2_RELEASE_SCOPE.md`, `provenance/V2_TRACE_MANIFEST.csv` and the historical runner contracts. This artifact provides numerical reproduction and authenticated source snapshots, **not a verified complete portable simulator rebuild**. Traces and executable binaries are not redistributed.

## Version history and licensing

The previous tag and numerical release remain historical snapshots. See `CHANGELOG.md` and `docs/archive/README_pre_v2.md`. Earlier artifact contracts and checksum snapshots must be interpreted in their original scope. Original third-party licenses remain in force; see `LICENSE`, `NOTICE.md`, and `LICENSE_SCOPE.md`.

The earlier numerical release is at https://github.com/Tusharkale-sys/ELSA-Prefetch-Throttling/releases/tag/elsa-numerical-evidence-v1.0.0 . No DOI is asserted here.
