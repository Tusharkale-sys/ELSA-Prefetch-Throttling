# ELSA E1-A + E2: Consolidated Post-Campaign Evidence and Manuscript Handoff

**Evidence status:** the previously reported full raw-log audits PASS. This document consolidates those results; it is not itself a fresh rerun or a new experimental preregistration. The Mac freeze script `ELSA_E3_001_FREEZE_E1A_E2_EVIDENCE_V1.py` independently executes the three SHA-pinned, read-only audits before archiving their complete outputs. Only its successful receipt constitutes the on-Mac evidence freeze.

**Scope:** ELSA only. Keep files from unrelated projects separate. Do not alter historic ELSA campaigns, source trees, receipts, or logs. No reruns, restarts, builds, or new simulation attempts are authorized by this report.

## 1. Experiment identities and provenance

| Item | E1-A DRAM sweep | E2 constrained joint architecture |
|---|---|---|
| Measured units | Broad24 (24 workload/trace identities) | Same Broad24, trace identities hash-matched |
| Hardware | Canonical C1, 6-wide, ROB 512; 48 KiB 12-way L1D, 1.25 MiB 20-way L2, 3 MiB 12-way LLC per core | Joint change: 2-wide fetch/decode/execute/retire, ROB 96, LQ 32, SQ 24, ROB partitions 12/24/60, L1D 32 KiB 4-way, L2 256 KiB 8-way, LLC allocation 512 KiB 8-way per core |
| DRAM rates | 400, 800, 1600 MT/s | 400 MT/s |
| DRAM channels/ranks | 1/1 | 1/1 |
| Arms | A1 (RL disabled, no fixed cap), OLD4 (RL=4 actions), NEW5 (RL=5 including OFF), F0 (permanent OFF) | Same A1/OLD4/NEW5/F0, plus fixed caps F1/F2/F4/F8 |
| Warm-up and ROI | 10M + 50M instructions per cell | 10M + 50M instructions per cell |
| Tested cells | 24 × 3 × 4 = **288** | 24 × 8 = **192** |
| Execution | **240** new runs in three single-shot phases, plus **48** hash-verified historic B1 400-MT/s OLD4/NEW5 records | **192** new serial runs, one isolated build |
| Complete data | **288/288 audit PASS** | **192/192 audit PASS** |

**Total distinct cells evaluated in E1-A and E2:** 480; **newly executed simulations:** 432; **reused historical E1-A records:** 48. E1-A's 240 new runs were split at verified pre-claim storage stops into 168 + 33 + 39; the final continuation documented the exceptional 1.5-GiB free-space operational threshold, without changing the scientific parameter grid. E2 ran all 192 arms serially in a single launch; elapsed execution ~6.33 h, 192/192 success, zero reported retries.

**Pinned original inputs/receipts:**

- E1-A preregistration SHA-256 `af3e7f51aa3be7015a6f58de65e82efdb10a826dc1c707154594ba0b3bf2efd5`.
- E1-A 288-cell manifest SHA-256 `a4a6c0c44331279f5d7bec1fb32451b688f0556244719a3d0de87de5684a4695`.
- E1-A final 240+48 receipt SHA-256 `f3bcee73910c83569fa01730eb15e7826609733707425fe3ccd0a705f9e2d475`.
- Canonical C1 executable SHA-256 `d9ef9eb497ffe4c21ddf83dcc9e4e476d8faf21f08164b428d90cbd9a9ab3695`.
- E2 preregistration SHA-256 `38c65bd462408e751e0f792c8f9a92bd2d5b2bfe91b26f2cd0a3382d6da35341`.
- E2 192-cell manifest SHA-256 `a91ab4064ef64d157a77c7834c993cc101172d562a6c11daf279d4721ecd3436`.
- E2 isolated executable SHA-256 `4f08b6d961cc402bafc21200f9b4638f3a6a69b601f45c5d9586c3f751bd0f60`.
- E2 final 192-cell receipt SHA-256 `b206d597c9616011050d419a6fe8ddba988b8b74e134f0fe54fe94c80439c357`.

## 2. E1-A: Bandwidth-dependent performance

Values below are paired geometric means of IPC ratios across all 24 workload identities. Units in the table are percentage gain relative to the named denominator.

| Comparison | 400 MT/s | 800 MT/s | 1600 MT/s |
|---|---:|---:|---:|
| NEW5 vs OLD4 | +0.42051% | +0.14084% | +0.04788% |
| NEW5 vs A1 | +4.17909% | +2.16569% | +0.95139% |
| OLD4 vs A1 | +3.74284% | +2.02200% | +0.90308% |
| NEW5 vs F0 | +0.34226% | +0.56996% | +0.83761% |

**P1 (incremental fifth-action benefit should decrease as bandwidth increases):** observed aggregate direction YES, but **fragile**. At 400/800/1600 MT/s the NEW5-vs-OLD4 95% workload-bootstrap intervals were [-0.06956,+1.13324]%, [-0.14345,+0.54053]%, and [-0.13753,+0.33954]%, respectively. Median gains were negative at all three rates. Excluding both `mcf` and `xalancbmk` changes the three GM gains to -0.04855%, -0.11154%, -0.08547%; hence the strictly monotone full-panel trend and the positive aggregate do not carry over unqualified.

**P2 (adaptive versus unthrottled advantage shrinks as bandwidth increases):** NEW5-vs-A1 is +4.17909%, +2.16569%, +0.95139% and OLD4-vs-A1 is +3.74284%, +2.02200%, +0.90308% across the three rates. Directional support is substantially stronger than P1. These are paired simulator measurements in a controlled rate sweep; they do not separately identify every traffic or memory-system mechanism.

**NEW5 versus permanent OFF F0:** +0.34226%, +0.56996%, +0.83761% GM as bandwidth rises. Fixed OFF need not be the universally best choice, although NEW5-vs-F0 at 400 MT/s has a bootstrap interval including zero.

## 3. E1-A: P3 action-selection mechanism

The schema was independently verified in all **72/72** NEW5 logs: `sberti_rl_action4_cap0_epochs` counts OFF-selected completed epochs; the sum of five action counts exactly matches `sberti_rl_epochs`. `sberti_rl_degree5_epochs` mirrors OFF action count.

**W13 (`410.bwaves-945B`) has zero completed RL epochs at 400, 800 and 1600 MT/s. Its OFF share is undefined (0/0), not zero.** This post-campaign missing-value handling is recorded as an analysis clarification, not a revised preregistered hypothesis. Its performance IPC remains included in all 24-workload IPC analyses.

| P3 statistic, complete-case N=23 | 400 MT/s | 800 MT/s | 1600 MT/s |
|---|---:|---:|---:|
| Equal-weighted workload mean OFF share | 28.32961% | 26.71363% | 21.13001% |
| Pooled epoch-weighted OFF share | 51.59428% | 53.28544% | 47.88101% |

Between 400 and 1600 MT/s, the equal-workload mean declines **7.19960 percentage points**; 16 workloads decline, 4 tie and 3 increase (two-sided sign-test p=0.004425). Yet the workload-bootstrap 95% interval for the mean change is [-17.46678,+3.55793] percentage points. Only **9/23** workloads show a *strict* decrease at both intermediate transitions, and pooled epoch-weighted shares are **not monotonic**. The direction survives exclusion of both `mcf` and `xalancbmk` (mean change -4.80436 pp on 21 workloads). Crucially, these counters reflect completed RL action selections, *not elapsed time in OFF state or directly measured suppressed traffic*.

**P3 verdict:** partial and aggregation-sensitive directional support, with prominent workload counterexamples (`soplex` and `libquantum` increase OFF usage).

**P4 (five fixed-cap winner changes across DRAM rates): not tested in E1-A**; A1/OLD4/NEW5/F0 provide no complete five-fixed-cap bandwidth panel.

## 4. E2: Constrained joint-architecture panel

The source-copy inventory passed **202/202**, the E2 altered header and one executable build were hash verified, all 24 traces passed, and all **192 claims, statuses, stdout/stderr hashes and independently recomputed IPCs passed**. The frozen E2 study changes the core, ROB partitions, and cache geometry jointly, not just one hardware variable.

| Paired geometric mean IPC comparison, 24 workloads | E1 canonical 400 MT/s | E2 constrained 400 MT/s |
|---|---:|---:|
| NEW5 vs OLD4 | +0.42051% | **+0.68148%** |
| NEW5 vs A1 | +4.17909% | **+4.45935%** |
| OLD4 vs A1 | +3.74284% | +3.75229% |
| NEW5 vs F0 | +0.34226% | +0.17445% |

E2 also gives F0 vs A1 **+4.27744%**. NEW5 vs A1 E2 has wins/ties/losses **21/1/2**, sign p=0.000066 and 95% workload-bootstrap [+1.67477%,+8.33461]%. NEW5 vs OLD4 E2 has **10/3/11**, sign p=1.000000 and workload-bootstrap [-0.13298%,+1.96510]%. Excluding both `mcf` and `xalancbmk` gives **-0.07901%** NEW5-vs-OLD4 E2 GM (N=22).

**P5 (more F0 optimal fixed caps than in canonical architecture):** E2 has F0 uniquely best in **7/24** workloads and in a tie for best in **2/24** more. Across five fixed caps, unique winner counts F0:7, F1:8, F2:3, F4:4, F8:0, plus ties. **The proposed increase versus E1 cannot be determined**, because the corresponding matched E1 fixed-cap F1/F2/F4/F8 panel was not executed.

**P6 (incremental NEW5-vs-OLD4 gain is larger in E2):** matched GM rises **+0.42051% → +0.68148%**; GM arithmetic difference **+0.26098 percentage points**. The paired cross-architecture multiplicative gain-ratio change is **+0.25988%**, 95% workload-bootstrap **[-0.10614%,+0.87746%]**. Directionally YES, but interval crosses zero. Do not attribute the change to core width *alone*.

**P7 (smaller retrospective fixed-cap oracle shortfall for NEW5):** mean **nonnegative relative-to-controller** shortfall for OLD4 **1.13373%**, NEW5 **0.41543%**, difference **+0.71829 pp**, workload-bootstrap [-0.13488,+2.06548] pp. These are shortfalls to the best measured fixed cap chosen *after looking at each workload*, not a deployable policy. The difference flips to **-0.08246 pp** when both influential workloads are excluded.

**P8 (more NEW5 OFF-selection under the constrained architecture):** on 23 matched workloads with completed RL epochs, equal-weight mean rises from **28.32961%** to **28.97460%** (paired mean **+0.64499 pp**), but the median is **-0.65710 pp**; 7 increase, 2 tie, 14 decrease. Bootstrap 95% for the paired mean **[-5.68074,+9.71030] pp**. Pooled epoch-weighted shares are 51.59428% E1 and 55.37567% E2; these weight workloads differently and are not interchangeable with equal-workload mean. W13 has zero epochs and remains NA in both architectures. **P8 verdict: mixed and not robust**.

## 5. Complete hypothesis disposition

| Hypothesis | Status | Core qualification |
|---|---|---|
| P1 | Directionally supported, fragile | Outlier sensitivity and workload-bootstrap intervals overlap zero |
| P2 | Strong descriptive support | Controlled bandwidth comparison; no independent simulator replication |
| P3 | Partial directional support | Complete-case N=23; equal-workload and pooled-epoch trends differ |
| P4 | Not evaluated | Missing full five-fixed-cap E1 rate sweep |
| P5 | E2 winners measured; increase untestable | Missing matched E1 F1/F2/F4/F8 panel |
| P6 | Directionally supported, uncertain | Joint core+cache architectural intervention; interval includes zero |
| P7 | Directionally supported, sensitive | Retrospective oracle; both-outlier exclusion reverses |
| P8 | Mixed / not robust | Paired median and majority of workloads do not show increased OFF |

## 6. Publication interpretation and methodological boundaries

1. **Main supported finding:** resource-sensitive adaptive throttling (both OLD4 and NEW5) can materially outperform the unthrottled A1 mode, with larger GM benefit at lower DRAM rates; this appears on both canonical and joint constrained configurations.
2. **Fifth-action contribution:** NEW5 implements controlled OFF and expands the representable action space, with useful selective wins. Its realized finite SARSA trajectories do **not** establish workload-universal or statistically robust IPC superiority over OLD4. Preserve this theory–practice distinction.
3. **Statistics:** each configuration was run **once**. All intervals and sign tests characterize **across-workload** variation, not independent same-cell simulator replication, and the tests are not adjusted for all exploratory comparisons.
4. **E2 attribution:** the joint intervention changes width, ROB, queue sizes, partitions and cache hierarchy. Don't claim an isolated width or cache causal effect.
5. **Mechanism measurement:** action selection by completed RL epochs is not residency time, nor a direct count of suppressed prefetches. Missing zero-epoch denominator is reported as NA, not zero.
6. **Operational history:** E1-A storage stops before claims, continuations with a documented threshold amendment, E2 single build and full campaign receipt, and 48 B1 reused results must remain attributed correctly. Never describe 480 as 480 newly executed runs.
7. **Comparators:** A1 (unthrottled), OLD4 (four-action RL), NEW5 (five-action RL), F0 (permanent OFF), and E2-only F1/F2/F4/F8 (constant cap) differ in actuation and must not be conflated.

## 7. Manuscript insertion plan (existing TECS `main.tex`)

Preserve the existing full-length technical account and **all T1–T6 theorems, equations and proofs**. Preserve prior architecture, RTL and FPGA evaluation, figure assets and bibliography unless an independently supported correction is needed. Do not shorten the paper merely to reduce page count.

- In `Experimental Methodology`, add the E1-A DRAM-sweep and E2 joint constrained-architecture design, exact arm semantics, frozen-source provenance, 480-cell accounting, single-attempt policy, reused B1 data and bootstrap units. Update any old sentence claiming only 400 MT/s was evaluated, *without overwriting the historical first-study description*.
- In `Experimental Evaluation`, add a compact bandwidth-response figure (both adaptive-vs-A1 curves, NEW5-vs-OLD4 inset) and a constrained-architecture matched comparison table. Make observed P1–P8 dispositions explicit; include OFF action histogram figure with both aggregation conventions, W13 NA, outlier sensitivity, and fixed-cap oracle caveat.
- In `Discussion and Threats to Validity`, integrate non-replication, joint-intervention non-identifiability, retrospective policy oracle, multiple-comparison interpretation and absence of P4/P5 matched baseline.
- Revise the **abstract and introduction last**, after all technical sections, figures, and references are finalized.
- Deliver the manuscript as an **Overleaf-ready complete `main.tex` source only** when the integrated revisions are complete. **Do not create a manuscript PDF or ZIP.**

## 8. External archive and scientific limits

The on-Mac evidence freeze consists of text audit outputs, the analytical synthesis, and hash-pinned references to frozen manifests/receipts. It **does not duplicate or modify** the original 480-cell data or conceal the fact that 48 E1-A baseline cells are reused. Frozen archive artifacts are historical snapshots, not prospective preregistration amendments. All interpretations remain conditional on the pinned simulator and workload configuration.
