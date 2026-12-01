# Cross-run replication

Primary: `results/final_NVIDIA-H100-80GB-HBM3` (80 preregistered + 11 supply-chain configurations, complete files only).
Each replica is compared with the primary on the configurations both ran (same problems, same seeds); nothing is pooled.

## Agreement per configuration

| Replica | Configs | Median T ratio | Median abs. latency deviation | Max | Within 10% | Mean acc. diff (pp) +- SD | abs diff > 2 pp | McNemar p<0.05 (raw / Bonferroni) | Answer agreement |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H100 replica | 55 | 1.008 | 2.5% | 12.9% | 54/55 | +0.09 +- 3.28 | 24/55 | 1 / 0 | 86% |

## Rule quantities recomputed from each run set alone

| Quantity | Primary (80 configs) | H100 replica (44 configs) |
|---|---|---|
| Rule 1: GSM8K L1 speedup, C=1 | 2.32 [2.19, 2.48] | 2.41 [2.26, 2.52] |
| Rule 1: QuALITY L1 speedup, C=1 | 2.24 [2.15, 2.37] | 2.30 [2.18, 2.42] |
| Rule 2: GSM8K L1 speedup, C=32 | 1.57 [1.50, 1.64] | n/a |
| Rule 2: QuALITY L1 speedup, C=32 | 1.32 [1.29, 1.39] | n/a |
| Rule 3: QuALITY caching loss, C=1 (s) | 0.94 [0.81, 1.08] | 1.05 [0.83, 1.21] |
| Rule 3: QuALITY caching loss, C=16 (s) | 14.33 [13.57, 15.13] | n/a |
| Rule 3: GSM8K caching loss, C=1 (% of T) | -1.5 | -0.2 |
| Rule 4: QuALITY L3 prefill cut, C=16 (%) | 7.7 | n/a |
| Rule 4: QuALITY L3/L1+L2 time ratio, C=16 | 0.91 [0.88, 0.97] | n/a |

## Verdicts

| Rule row | Primary | H100 replica |
|---|---|---|
| 1 gsm8k L1 speedup at C=1 | met | met |
| 1 quality L1 speedup at C=1 | met | met |
| 2 gsm8k L1 gain C=32 vs C=1 | met | pending |
| 2 quality L1 gain C=32 vs C=1 | met | pending |
| 3 QuALITY L2 loss C=16 vs C=1 | met | pending |
| 3 GSM8K L2 loss at C=1 | met | met |
| 4 QuALITY L3 at C=16: prefill cut, median T cut | not met | pending |
| 5 gsm8k noise floor: BASE repeat vs BASE (seed 0) | - | - |
| 5 gsm8k par apc=on vs BASE, C=1 | held | held |
| 5 gsm8k l3a apc=on vs BASE, C=1 | held | held |
| 5 gsm8k l3 apc=on vs BASE, C=1 | held | held |
| 5 gsm8k par apc=off vs BASE, C=1 | held | held |
| 5 gsm8k seq apc=off vs BASE, C=1 | held | held |
| 5 quality noise floor: BASE repeat vs BASE (seed 0) | - | - |
| 5 quality par apc=on vs BASE, C=1 | held | held |
| 5 quality l3a apc=on vs BASE, C=1 | held | held |
| 5 quality l3 apc=on vs BASE, C=1 | held | held |
| 5 quality par apc=off vs BASE, C=1 | held | held |
| 5 quality seq apc=off vs BASE, C=1 | held | held |

A verdict computed from a replica that lacks some configurations or seeds uses only what that replica ran; `n/a` means it did not run the configurations the rule needs.

## Largest latency deviations (same GPU type)

| Replica | Configuration | Primary T (s) | Replica T (s) | Ratio | Acc. diff (pp) |
|---|---|---:|---:|---:|---:|
| H100 replica | gsm8k seq apc=off C=1 s0 | 5.98 | 6.75 | 1.129 | -1.0 |
| H100 replica | gsm8k seq apc=on C=1 s0 | 6.39 | 6.87 | 1.074 | -4.0 |
| H100 replica | gsm8k l3a apc=on C=1 s0 | 2.61 | 2.80 | 1.071 | +2.0 |
| H100 replica | quality par apc=off C=1 s0 | 4.01 | 4.28 | 1.068 | -1.0 |
| H100 replica | gsm8k l3a apc=on C=1 s2 | 2.68 | 2.86 | 1.067 | +1.0 |
