# Final run: results

36 test questions × 4 arms × 3 repeats = 432 answers. Commit `14487af`. Rule 4 capped 0 verdict(s).

## C1: cost (primary)

- A0 total (mean of 3 repeats): **$0.0974**; A3: **$0.0101**
- Reduction **89.6%**, 95% bootstrap CI **83.5% to 94.2%**
- **C1 HOLDS** (needs the lower end ≥ 40%)

## C2: quality, non-inferiority (primary)

- Mean score A0 **0.986**, A3 **0.944**
- Mean d = A3 − A0: **-0.0417** (SD 0.108)
- 90% bootstrap CI **-0.0741 to -0.0139** (decides); paired t 90% CI -0.0721 to -0.0112
- Wilcoxon signed-rank p = 0.062 (robustness)
- **C2 INCONCLUSIVE** (needs the lower end > −0.0625)

## Every arm

| Arm | Cost (mean/repeat) | Correct | Partial | Wrong | Halluc. | Errors | Score | Cost per correct | In tok/q | Out tok/q | Reasoning/q | p50 s | p90 s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 | $0.0974 | 105 | 3 | 0 | 0 | 0 | 0.986 | $0.002784 | 886 | 101 | 7 | 3.52 | 5.46 |
| A1 | $0.0763 | 105 | 3 | 0 | 0 | 0 | 0.986 | $0.002179 | 686 | 79 | 4 | 2.99 | 4.66 |
| A2 | $0.0059 | 101 | 7 | 0 | 0 | 0 | 0.968 | $0.000175 | 686 | 192 | 130 | 2.15 | 3.84 |
| A3 | $0.0101 | 97 | 10 | 1 | 0 | 0 | 0.944 | $0.000312 | 713 | 179 | 113 | 2.10 | 3.47 |

Counts are over all 3 repeats (108 answers per arm).

## Routing (C3, exploratory)

| Per repeat (mean of 3) | Cost | Score (of 36) |
|---|---|---|
| A3 Tokenomics | $0.0101 | 34.00 |
| R random, same number sent to Sol | $0.0108 | 34.86 |
| O oracle | $0.0100 | 36.00 |
| A1 always Sol | $0.0763 | 35.50 |
| A2 always Luna | $0.0059 | 34.83 |

Sent to Sol by A3 per repeat: [2, 3, 2]. Share of the oracle's saving captured: **100%**.

## Other comparisons (exploratory)

- token techniques alone (A1 vs A0): cost +21.7% saving; score +0.000
- Luna + techniques vs baseline: cost +93.9% saving; score -0.019
- Luna vs Sol, both with techniques: cost +92.3% saving; score -0.019
- full system vs Sol + techniques: cost +86.8% saving; score -0.042

## FAQ shortcut (C4, exploratory)

- A3 answers served by the FAQ: 0 of 108; verdicts: {}
- **Safety failures (wrong/hallucinated FAQ answers): 0** 

## Per category (descriptive; 3–5 questions each)

| Category | n | A0 score | A3 score | A0 cost | A3 cost |
|---|---|---|---|---|---|
| billing_dispute | 5 | 1.00 | 0.93 | $0.0149 | $0.0012 |
| order_status | 4 | 1.00 | 0.83 | $0.0122 | $0.0008 |
| out_of_scope | 4 | 1.00 | 0.96 | $0.0084 | $0.0023 |
| policy_edge_case | 4 | 1.00 | 1.00 | $0.0116 | $0.0007 |
| product_comparison | 4 | 1.00 | 1.00 | $0.0133 | $0.0006 |
| product_info | 3 | 0.83 | 0.83 | $0.0065 | $0.0003 |
| simple_faq | 4 | 1.00 | 0.92 | $0.0086 | $0.0005 |
| technical_api | 5 | 1.00 | 1.00 | $0.0132 | $0.0025 |
| troubleshooting | 3 | 1.00 | 1.00 | $0.0087 | $0.0012 |

## Repeat-to-repeat variation

- A0: verdict differs between repeats on 0 of 36 questions
- A1: verdict differs between repeats on 3 of 36 questions
- A2: verdict differs between repeats on 6 of 36 questions
- A3: verdict differs between repeats on 5 of 36 questions

