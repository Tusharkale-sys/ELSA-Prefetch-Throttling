# Portable ELSA v2 numerical reproduction

Run from the repository root:

    python3 -B scripts/analysis/reproduce_elsa_v2.py

Only Python standard-library modules and exported numerical
datasets are required.

The analysis reproduces 32 principal IPC/DRAM comparisons,
the historical oracle shortfalls, exclusion sensitivities,
the paired architecture contrast and OFF-share estimates.

The retrospective oracle denominator is identified by
reproducing all 48 original per-workload shortfall values,
then verifying the historical aggregate results.

Independent sign tests use exact-zero ties. Independent
bootstrap intervals use 20,000 workload-level resamples
with seed 20261116 and explicit order-statistic endpoints.

These are not replacements for historical uncertainty
intervals or tie conventions.

The E1 historical shared-RNG candidate is reported
separately, with each interval's exact-match status.
Complete historical statistical-convention verification
remains a separate release check.

The E32/128 historical action-space quarantine is preserved.
The fixed-cap oracle is retrospective, not a deployable
online policy.

The exact B2 derived header is included with SHA-256
provenance. Complete portable simulator reconstruction
has not yet been established.

No simulations, builds or FPGA synthesis are performed.
