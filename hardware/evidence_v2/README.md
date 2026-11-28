# Hardware and source evidence for ELSA v2.0

## B3 and H7

B3 preserves the matched OLD4 and NEW5 direct FPGA synthesis
RTL and historical reports. H7 preserves the retimed
implementation and its separate FPGA synthesis report.

The FPGA resource counts and achieved frequencies are
historical measured synthesis results. H7 does not meet
the synthesis tool's 100 MHz clock constraint.

These are not measurements of integrated processor
critical-path timing, ASIC area, power or energy.

## H7C

The H7C reproduction directory contains authenticated
replay inputs, reference and optimized RTL, testbench,
and verifier.

The additional independent replay receipt and log are
historical evidence, not a newly executed replay.

The replay does not establish exhaustive formal equivalence.

## Source variants

The original public simulator source remains unchanged.

The C1 source and header are byte-identical frozen copies.
The source difference is the single initialization change
from rl_action = 1 to rl_action = 3.

The initial physical degree remains 8.

The E2 header is authenticated against the changed-header
hash in the pinned E2 manifest. The thirteen joint
architecture macro changes are documented separately.

B2 source inventory and build provenance are included.
The derived header SHA-256 is recorded in the inventory.
Copying the exact changed header remains pending.

These source snapshots are not yet a complete portable
simulator build.

## Provenance and path sanitization

V2_HARDWARE_SOURCE_EXPORT.json records original and
exported SHA-256 hashes for all 24 copied artifacts.

RTL and simulator source are exported byte-identically.

Selected historical metadata and reports substitute the
original ELSA workspace and home-directory prefixes with
public placeholders.

Sanitized reports are not represented as byte-identical
originals. Their original frozen hashes are retained.

Historical checksum manifest snapshots are preserved
as evidence and are not checksum inventories of the
relocated public directory.

No simulator binaries, traces or raw simulation logs
are redistributed by this export.

Third-party source licensing is not changed. Final
licensing and reproducibility audits remain required.

Four analytical report copies also substitute nontechnical project names in scope statements. The original frozen report paths and hashes are preserved in the provenance mapping; numerical content is unchanged.
