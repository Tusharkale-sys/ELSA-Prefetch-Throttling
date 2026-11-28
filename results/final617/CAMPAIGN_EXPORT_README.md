# Final617 campaign-separated numerical export

This export preserves 617 archived experiment records:

- MASTER14: 336
- E32_128: 72
- PROSPECTIVE72: 72
- T5_112: 112
- HELDOUT25: 25

Each campaign contains manifest.csv, per_run.csv, and
audit_summary.json.

## Seed provenance

The original public IPC CSV remains unchanged. It contains
612 numeric seed entries and five descriptive seed entries
for HELDOUT25 workload H5, sequences 613-617.

The five descriptive entries read:

    matched-within-unit; exact seed not printed in final extract

Authenticated original status files and simulator stdout
logs establish actual seed 170 for all five records.

The new manifests preserve public_seed_original,
expected_seed and actual_seed separately.

The experiment matrix contains 592 numeric preregistered
seeds and 25 MATCH_WITHIN_UNIT requirements.

All 617 simulator stdout seeds were corroborated against
the status records. All 78 campaign/unit seed groups are
internally consistent.

## Numerical precision

ipc_reported preserves the original public IPC representation.
ipc_from_counters is retired instructions divided by cycles.

Historical analyses use their original reported precision.
The two IPC columns must not be silently interchanged.

DRAM completed transactions are the sum of the four
channel-0 read/write row-buffer hit/miss counters.

## Historical quarantine

The E32_128 historical OLD4/NEW5 comparison contains
24 excluded pairs (48 records). These are preserved and
explicitly marked as quarantined. They are not valid evidence
of a five-action treatment.

## Verification scope

Recorded PASS statuses, status hashes, log hashes, simulator
seeds, reported IPC values, DRAM counters, and recorded
trace/executable hash fields were authenticated.

This export does not constitute a new execution, independent
observation of process exit codes, or physical rehashing of
every trace and simulator executable.

Campaigns remain separate. The 617 archived records are
not 617 independent statistical replications.

No original public files or frozen evidence were modified.
No raw simulation logs, traces or executable binaries are
included in this numerical export.
