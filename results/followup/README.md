# Follow-up numerical evidence

These numerical exports are separate from Final617.

| Study | Logical cells | New executions | Reuses |
| --- | ---: | ---: | ---: |
| C0_C1 | 24 | 24 | 0 |
| B1 | 48 | 40 | 8 |
| B2 | 48 | 48 | 0 |
| E1A | 288 | 240 | 48 |
| E2 | 192 | 192 | 0 |
| Total | 600 | 544 | 56 |

The counts refer to included completed records, not every
historical attempt or independent statistical replication.

## Historical reuse

B1 reuses eight authenticated corrected-initialization
C1 executions. E1-A reuses 48 B1 records at 400 MT/s:
40 direct B1 executions and eight originating in C1.

The logical record identifier, immediate origin identifier,
physical execution identifier, and corresponding receipt
hashes are preserved separately.

The E1-A manifest's reuse field is Boolean. Its historical
origins are established by matching workload index, workload
name, arm, seed, trace hash and executable hash against B1,
then resolving any B1-to-C1 reuse chain.

## Simulator seeds

The actual simulator seed is corroborated by the exact
champsim_seed stdout line in authenticated logs.

The E2 status schema does not contain a seed field.
Nevertheless, all 192 E2 manifest seeds match simulator
stdout. No E2 seed is manifest-only.

## Precision and DRAM counters

ipc_recorded preserves the receipt's numerical value.
ipc_from_counters is derived from retired instructions
divided by cycles. Follow-up IPC comparisons use the
counter-derived full-precision values.

DRAM completed transactions are the sum of four channel-0
read/write row-buffer hit/miss counters.

Final617 historical reported-precision IPC analyses must
not be silently mixed with these follow-up analyses.

## NEW5 action histograms

NEW5_action_histograms.csv contains 96 logical records:
72 E1-A and 24 E2 observations.

Actions 0 through 4 correspond to caps 1, 2, 4, 8 and 0.
Cap zero is OFF for the controlled SmartStride path.

Both explicit and legacy action counter names were checked.
The histogram counts sum to the recorded epoch total.

Four W13 observations contain zero epochs. Their OFF
shares are undefined and represented as NA, not zero.

Equal-workload aggregation excludes undefined shares.
Epoch-weighted aggregation divides pooled OFF epochs
by pooled total epochs.

## Scientific boundaries

E1-A is a DRAM-rate sweep. E2 changes a joint constrained
architecture configuration; individual causal contributions
cannot be identified from this comparison.

The five-cap per-workload fixed-policy oracle is retrospective
and is not a deployable online controller.

The historical Final617 E32/128 OLD4/NEW5 comparison remains
quarantined. The later B2 corrected-initialization study is
separate and does not erase that historical limitation.

All original experiments and frozen records remain unchanged.
No simulator, trace, executable or raw log is redistributed
by this numerical export.

Bootstrap interval reproduction, detailed statistical tests
and complete manuscript-to-data mapping are handled in
the subsequent release analysis stage.
