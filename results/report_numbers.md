# Report numbers not printed by pilot.analyze

## Table 2: C=1, mean +- SD over seeds 0-2

| Task | Configuration | Median T (s) | Speedup vs BASE | Prefill tok. | Cache | Accuracy (%) |
|---|---|---:|---|---:|---:|---:|
| gsm8k | BASE (sequential, cache on) | 6.48 +- 0.09 | 1.00 [1.00, 1.00] | 1,832 | 41% | 85.7 +- 3.5 |
| gsm8k | Neither lever | 6.41 +- 0.45 | 0.99 [0.93, 1.05] | 3,072 | 0% | 86.0 +- 2.6 |
| gsm8k | L1 only | 2.77 +- 0.03 | 2.35 [2.19, 2.52] | 3,090 | 0% | 84.7 +- 1.2 |
| gsm8k | L1+L2 | 2.69 +- 0.06 | 2.32 [2.19, 2.48] | 1,824 | 41% | 86.0 +- 3.5 |
| gsm8k | L1+L2+L3a | 2.72 +- 0.14 | 2.31 [2.20, 2.47] | 1,820 | 43% | 83.7 +- 2.5 |
| gsm8k | L1+L2+L3 | 3.04 +- 0.07 | 2.06 [1.93, 2.22] | 1,212 | 70% | 84.3 +- 4.5 |
| gsm8k | Single agent | 1.25 +- 0.02 | 5.17 [4.89, 5.55] | 96 | 24% | 81.3 +- 3.1 |
| quality | BASE (sequential, cache on) | 6.89 +- 0.10 | 1.00 [1.00, 1.00] | 8,346 | 80% | 74.3 +- 3.5 |
| quality | Neither lever | 7.88 +- 0.14 | 0.88 [0.85, 0.93] | 42,584 | 0% | 73.7 +- 0.6 |
| quality | L1 only | 4.04 +- 0.03 | 1.72 [1.65, 1.84] | 42,507 | 0% | 73.0 +- 5.3 |
| quality | L1+L2 | 3.12 +- 0.09 | 2.24 [2.15, 2.37] | 8,424 | 80% | 75.0 +- 2.6 |
| quality | L1+L2+L3a | 3.14 +- 0.01 | 2.17 [2.09, 2.34] | 8,421 | 83% | 76.3 +- 2.3 |
| quality | L1+L2+L3 | 3.06 +- 0.12 | 2.27 [2.17, 2.42] | 7,764 | 86% | 77.0 +- 3.0 |
| quality | Single agent | 1.47 +- 0.03 | 4.54 [4.35, 4.86] | 6,670 | 0% | 71.3 +- 2.1 |

## Table 3: load sweep (C=1 averages seeds 0-2; C>1 is seed 0)

| Task | C | BASE | L1 only | L1+L2 | +L3 | L1 speedup | L2 loss |
|---|---:|---:|---:|---:|---:|---|---:|
| gsm8k | 1 | 6.50 | 2.77 | 2.81 | 3.15 | 2.32 [2.19, 2.48] | -1% |
| gsm8k | 4 | 6.91 | 3.29 | 3.07 | 3.40 | 2.25 [2.16, 2.34] | +7% |
| gsm8k | 16 | 8.10 | 4.91 | 4.22 | 4.34 | 1.92 [1.85, 1.98] | +16% |
| gsm8k | 32 | 9.26 | 6.85 | 5.91 | 6.47 | 1.57 [1.50, 1.64] | +16% |
| quality | 1 | 7.00 | 4.07 | 3.13 | 3.08 | 2.24 [2.15, 2.37] | +30% |
| quality | 4 | 9.11 | 8.35 | 4.47 | 4.52 | 2.04 [1.91, 2.12] | +87% |
| quality | 16 | 15.23 | 24.48 | 10.15 | 9.20 | 1.50 [1.45, 1.57] | +141% |
| quality | 32 | 23.12 | 46.46 | 17.47 | 15.80 | 1.32 [1.29, 1.39] | +166% |

## Section 5.7: what the second round does (C=1, seeds 0-2, 300 debates per row)

| Task | Config | Single agent | Round-1 vote | Final | Fixed | Broke | Unanimous (acc.) | Split (acc.) | Unparsed |
|---|---|---:|---:|---:|---:|---:|---|---|---:|
| gsm8k | seq | 81.3% | 85.0% | 85.7% | 8 | 6 | 83% (96%) | 17% (37%) | 0/900 |
| gsm8k | par | 81.3% | 84.3% | 86.0% | 8 | 3 | 83% (94%) | 17% (44%) | 0/900 |
| gsm8k | l3 | 81.3% | 85.0% | 84.3% | 5 | 7 | 84% (93%) | 16% (38%) | 0/900 |
| quality | seq | 71.3% | 74.7% | 74.3% | 21 | 22 | 74% (87%) | 26% (39%) | 2/900 |
| quality | par | 71.3% | 76.7% | 75.0% | 11 | 16 | 78% (86%) | 22% (36%) | 2/900 |
| quality | l3 | 71.3% | 77.7% | 77.0% | 7 | 9 | 86% (83%) | 14% (40%) | 1/900 |

## Other numbers quoted in the text
- gsm8k C=1: mean answer tokens L1+L2 188, L3a 187, L3 217 (+15%); mean warm-up latency L3a 16 ms, L3 24 ms
- gsm8k C=16: mean answer tokens L1+L2 196, L3a 191, L3 221 (+13%); mean warm-up latency L3a 45 ms, L3 51 ms
- gsm8k C=32: mean answer tokens L1+L2 193, L3a 191, L3 221 (+15%); mean warm-up latency L3a 245 ms, L3 313 ms
- quality C=1: mean answer tokens L1+L2 173, L3a 175, L3 167 (-4%); mean warm-up latency L3a 195 ms, L3 119 ms
- quality C=16: mean answer tokens L1+L2 174, L3a 175, L3 170 (-2%); mean warm-up latency L3a 343 ms, L3 222 ms
- quality C=32: mean answer tokens L1+L2 175, L3a 174, L3 168 (-4%); mean warm-up latency L3a 651 ms, L3 414 ms
- C=1: parallel run faster than the sequential run's critical path in 220/600 problems; parallel T / its own critical path: median 1.001, min 1.000
- QuALITY C=16 prefill per debate: mean L1+L2 7,606, L3 7,019 (total cut 7.7%); median 8,257 -> 7,721 (6.5%)
- gsm8k: largest seed-to-seed SD of median T is Neither lever (0.45 s)
- quality: largest seed-to-seed SD of median T is Neither lever (0.14 s)

- GSM8K trailing-period parsing quirk: stripping a final '.' would change the verdict of 7 of 7600 debates; no rule verdict changes

## Qualitative examples (gsm8k, BASE, seeds 0-2; shortest question of each kind)

### Round 2 fixes the answer: gsm8k-test-1050 (seed 1)

Prompt: Can you solve the following math problem? It is approximately 1955 kilometers from San Diego, California to New York City, New York. If Bernice drove 325 kilometers for 4 days, how many kilometers will she still need to drive? Explain your reasoning. Your final answer should be a single numerical number, in the form \boxed{answer}, at the end of your response. 

Gold: 655. Round-1 answers: ['655', '1630', '1630']. Round-2 answers: ['1630', '655', '655']. Final: 655.
- Round 1, agent 1: To find out how many kilometers Bernice still needs to drive, we first need to determine how far she has driven and then subtract that from the total distance to New York City. Bernice drove 325 kilometers per day for 4 days. To find the total distance she has driven, we multiply the daily distance by the number of days: 325 kilometers/day * 4 days = 1300 kilometers Now, we subtract the distance she has driven from the total distance to New York City: 1955 kilometers (total distance) - 1300 kilometers (distance driven) = 655 kilometers So, Bernice still needs to drive 655 kilometers to reach N...
- Round 1, agent 2: To find out how many kilometers Bernice still needs to drive, we first need to calculate the total distance she has driven. Distance driven = Speed x Time However, we are given the distance driven, which is 325 kilometers, and the time taken, which is 4 days. We are also given the total distance from San Diego, California to New York City, New York, which is approximately 1955 kilometers. To find out how many kilometers Bernice still needs to drive, we need to subtract the distance she has already driven from the total distance. Distance still needed to drive = Total distance - Distance driven...
- Round 1, agent 3: To find out how many kilometers Bernice still needs to drive, we first need to find out how far she has driven in total, and then subtract that from the total distance to New York City. We know Bernice drove 325 kilometers for 4 days, but we don't know if she drove the same distance every day. However, the problem doesn't ask for the daily distance, it asks for the total distance she still needs to drive. We can find the total distance Bernice has driven by multiplying the daily distance by the number of days. However, since we don't know the daily distance, we can't do that. But we can use th...
- Round 2, agent 1: Based on the provided information and the solutions from other agents, it appears that there are two approaches to solve the problem. One approach is to directly subtract the distance driven from the total distance: Distance still needed to drive = Total distance - Distance driven = 1955 km - 325 km = 1630 km This approach does not require finding the daily distance or the total distance driven. The other approach is to first find the daily distance, but it leads to the same result: Daily distance = 325 kilometers / 4 days Total distance driven = Daily distance * Number of days Total distance ...
- Round 2, agent 2: Based on the provided solutions from other agents, I realize that there are actually two different ways to solve this problem. One solution calculates the daily distance by dividing the total distance driven by the number of days, and then uses this daily distance to find the total distance driven. However, this method assumes that Bernice drove the same distance every day, which is not explicitly stated in the problem. Another solution directly calculates the total distance driven by multiplying the daily distance by the number of days, but this method also assumes that Bernice drove the same...
- Round 2, agent 3: Based on the information provided, I can see that the correct approach to solve the problem is to subtract the distance Bernice has driven from the total distance to New York City. Since the problem doesn't provide any additional information about Bernice's driving speed or daily distance, we can directly subtract the distance she has driven from the total distance. Distance still needed to drive = Total distance - Distance driven = 1955 km - 325 km = 1630 km However, this solution is not the only one. Another agent provided a solution where Bernice drove 325 kilometers per day for 4 days, and...

### Round 2 breaks the answer: gsm8k-test-1048 (seed 1)

Prompt: Can you solve the following math problem? Ben bought a car for $20000 in 2007. The price of the car depreciates at a constant rate of 21% per year. Find the price of the car in the year 2010. Explain your reasoning. Your final answer should be a single numerical number, in the form \boxed{answer}, at the end of your response. 

Gold: 7400. Round-1 answers: ['7400', '9840', '9858.58']. Round-2 answers: ['9840', '9858.58', '7400']. Final: 9840.
- Round 1, agent 1: To find the price of the car in 2010, we need to calculate the depreciation for each year from 2007 to 2010. First, let's find the price of the car in 2008. The price of the car in 2008 is 100% - 21% = 79% of the original price. 79% of $20000 is 0.79 * $20000 = $15800. Next, let's find the price of the car in 2009. The price of the car in 2009 is 79% - 21% = 58% of the original price. 58% of $20000 is 0.58 * $20000 = $11440. Finally, let's find the price of the car in 2010. The price of the car in 2010 is 58% - 21% = 37% of the original price. 37% of $20000 is 0.37 * $20000 = $7400. Therefore,...
- Round 1, agent 2: To find the price of the car in 2010, we need to calculate the depreciation for each year from 2007 to 2010. In 2007, the car was bought for $20000. To find the price in 2008, we need to calculate 21% of $20000 and subtract it from $20000. 21% of $20000 = 0.21 * $20000 = $4200 Price in 2008 = $20000 - $4200 = $15800 In 2009, the car depreciated by 21% of its price in 2008. 21% of $15800 = 0.21 * $15800 = $3328 Price in 2009 = $15800 - $3328 = $12472 In 2010, the car depreciated by 21% of its price in 2009. 21% of $12472 = 0.21 * $12472 = $2621.52 Price in 2010 = $12472 - $2621.52 = $9840.48 Ro...
- Round 1, agent 3: To find the price of the car in the year 2010, we need to calculate the depreciation of the car for each year from 2007 to 2010. In 2007, the car was bought for $20,000. To find the depreciation for the year 2008, we need to calculate 21% of $20,000, which is 0.21 * 20,000 = $4,200. So, the price of the car in 2008 is $20,000 - $4,200 = $15,800. In 2009, the car depreciates by 21% of $15,800, which is 0.21 * 15,800 = $3,318. So, the price of the car in 2009 is $15,800 - $3,318 = $12,482. In 2010, the car depreciates by 21% of $12,482, which is 0.21 * 12,482 = $2,623.42. So, the price of the ca...
- Round 2, agent 1: After reviewing the solutions from other agents, I found that there is a slight variation in the rounding of the final answer. The original solution I provided was $7400, but the other agents' solutions are closer to each other: $9840 and $9858.58. Considering that the price of the car depreciates at a constant rate of 21% per year, it's reasonable to expect the price to be close to these values. However, if I had to choose one answer, I would select the one that is closer to the original solution I provided, but taking into account the other agents' solutions, I would say the correct answer i...
- Round 2, agent 2: Comparing the solutions from other agents, we can see that the prices of the car in 2010 are $7400, $9858.58, and the original solution I provided was $9840.48. However, it seems that the solutions from other agents are more accurate and consistent. The price of the car in 2010 is $7400 according to one agent, and $9858.58 according to another agent. Considering these values, the most accurate answer is likely to be $9858.58. \boxed{9858.58}
- Round 2, agent 3: Based on the solutions provided by other agents, I see that all of them used a similar approach to calculate the depreciation of the car. However, one agent used a more straightforward approach by calculating the percentage of the original price remaining each year. Using this approach, we can see that the price of the car in 2008 is 79% of the original price, in 2009 is 58% of the original price, and in 2010 is 37% of the original price. To find the price of the car in 2010, we can multiply the original price by the remaining percentage: Original price: $20,000 Remaining percentage in 2010: 3...
