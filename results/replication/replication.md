# Cross-run replication

Primary: `results/final_NVIDIA-H100-80GB-HBM3` (80 preregistered + 11 supply-chain configurations, complete files only).
Each replica is compared with the primary on the configurations both ran (same problems, same seeds); nothing is pooled.

## Agreement per configuration

| Replica | Configs | Median T ratio | Median abs. latency deviation | Max | Within 10% | Mean acc. diff (pp) +- SD | abs diff > 2 pp | McNemar p<0.05 (raw / Bonferroni) | Answer agreement |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Arihanth H100 | 55 | 1.008 | 2.5% | 12.9% | 54/55 | +0.09 +- 3.28 | 24/55 | 1 / 0 | 86% |
| Arihanth A100-80GB | 23 | 1.886 | 88.6% | 112.5% | 0/23 | -0.17 +- 3.67 | 10/23 | 0 / 0 | 86% |
| Arihanth A100-40GB | 8 | 2.165 | 116.5% | 122.4% | 0/8 | +0.50 +- 2.69 | 3/8 | 0 / 0 | 88% |

## Rule quantities recomputed from each run set alone

| Quantity | Primary (80 configs) | Arihanth H100 (44 configs) | Arihanth A100-80GB (23 configs) | Arihanth A100-40GB (8 configs) |
|---|---|---|---|---|
| Rule 1: GSM8K L1 speedup, C=1 | 2.32 [2.19, 2.48] | 2.41 [2.26, 2.52] | 2.28 [2.17, 2.44] | 2.31 [2.20, 2.56] |
| Rule 1: QuALITY L1 speedup, C=1 | 2.24 [2.15, 2.37] | 2.30 [2.18, 2.42] | 2.23 [2.12, 2.35] | 2.39 [2.20, 2.51] |
| Rule 2: GSM8K L1 speedup, C=32 | 1.57 [1.50, 1.64] | n/a | n/a | n/a |
| Rule 2: QuALITY L1 speedup, C=32 | 1.32 [1.29, 1.39] | n/a | n/a | n/a |
| Rule 3: QuALITY caching loss, C=1 (s) | 0.94 [0.81, 1.08] | 1.05 [0.83, 1.21] | 2.67 [2.21, 3.23] | n/a |
| Rule 3: QuALITY caching loss, C=16 (s) | 14.33 [13.57, 15.13] | n/a | n/a | n/a |
| Rule 3: GSM8K caching loss, C=1 (% of T) | -1.5 | -0.2 | 4.0 | n/a |
| Rule 4: QuALITY L3 prefill cut, C=16 (%) | 7.7 | n/a | n/a | n/a |
| Rule 4: QuALITY L3/L1+L2 time ratio, C=16 | 0.91 [0.88, 0.97] | n/a | n/a | n/a |

## Verdicts

| Rule row | Primary | Arihanth H100 | Arihanth A100-80GB | Arihanth A100-40GB |
|---|---|---|---|---|
| 1 gsm8k L1 speedup at C=1 | met | met | met | met |
| 1 quality L1 speedup at C=1 | met | met | met | met |
| 2 gsm8k L1 gain C=32 vs C=1 | met | pending | pending | pending |
| 2 quality L1 gain C=32 vs C=1 | met | pending | pending | pending |
| 3 QuALITY L2 loss C=16 vs C=1 | met | pending | pending | pending |
| 3 GSM8K L2 loss at C=1 | met | met | met | pending |
| 4 QuALITY L3 at C=16: prefill cut, median T cut | not met | pending | pending | pending |
| 5 gsm8k noise floor: BASE repeat vs BASE (seed 0) | - | - | - | n/a |
| 5 gsm8k par apc=on vs BASE, C=1 | held | held | held | held |
| 5 gsm8k l3a apc=on vs BASE, C=1 | held | held | held | held |
| 5 gsm8k l3 apc=on vs BASE, C=1 | held | held | held | held |
| 5 gsm8k par apc=off vs BASE, C=1 | held | held | held | n/a |
| 5 gsm8k seq apc=off vs BASE, C=1 | held | held | held | n/a |
| 5 quality noise floor: BASE repeat vs BASE (seed 0) | - | - | - | n/a |
| 5 quality par apc=on vs BASE, C=1 | held | held | REGRESSION | REGRESSION |
| 5 quality l3a apc=on vs BASE, C=1 | held | held | REGRESSION | held |
| 5 quality l3 apc=on vs BASE, C=1 | held | held | held | n/a |
| 5 quality par apc=off vs BASE, C=1 | held | held | REGRESSION | n/a |
| 5 quality seq apc=off vs BASE, C=1 | held | held | REGRESSION | n/a |

A verdict computed from a replica that lacks some configurations or seeds uses only what that replica ran; `n/a` means it did not run the configurations the rule needs.

## Largest latency deviations (same GPU type)

| Replica | Configuration | Primary T (s) | Replica T (s) | Ratio | Acc. diff (pp) |
|---|---|---:|---:|---:|---:|
| Arihanth H100 | gsm8k seq apc=off C=1 s0 | 5.98 | 6.75 | 1.129 | -1.0 |
| Arihanth H100 | gsm8k seq apc=on C=1 s0 | 6.39 | 6.87 | 1.074 | -4.0 |
| Arihanth H100 | gsm8k l3a apc=on C=1 s0 | 2.61 | 2.80 | 1.071 | +2.0 |
| Arihanth H100 | quality par apc=off C=1 s0 | 4.01 | 4.28 | 1.068 | -1.0 |
| Arihanth H100 | gsm8k l3a apc=on C=1 s2 | 2.68 | 2.86 | 1.067 | +1.0 |
