# Final run: human check and the C2 decision

Human grader: Rahul, alone (see NOTES.md). 133 answers graded (72 core + 61 the AI marked not confident). Rule 4 capped 0 of his verdicts.

## Agreement (§5)

- **Core 72 (repeat 1 of A0 and A3): Cohen's κ = 0.10** (raw agreement 86.1%; agreement expected by chance 84.6%)
- All 133 human-checked answers: κ = 0.01, raw agreement 72.2%
- Core 72, AI × human: {('correct', 'correct'): 61, ('correct', 'partial'): 7, ('partial', 'partial'): 1, ('partial', 'correct'): 3}
- **κ < 0.6**: by the registered rule, **C2 is decided on the human verdicts for repeat 1 (A0 vs A3)**; the AI results (all 3 repeats, results_ai.md) are secondary.

## C2 on the human verdicts, repeat 1 (decides)

- Mean score A0 **0.958** {'correct': 33, 'partial': 3}, A3 **0.931** {'correct': 31, 'partial': 5}
- Mean d = A3 − A0: **-0.0278** (SD 0.116); questions that differ: [('t003', -0.5), ('t030', -0.5)]
- 90% bootstrap CI **-0.0556 to +0.0000**; paired t 90% CI -0.0605 to +0.0049; Wilcoxon p = 0.500
- **C2 HOLDS** (needs the lower end > −0.0625)

## For comparison: C2 on the AI verdicts, same 72 answers

- Mean score A0 **0.986** {'correct': 35, 'partial': 1}, A3 **0.958** {'correct': 33, 'partial': 3}
- Mean d = A3 − A0: **-0.0278** (SD 0.116); questions that differ: [('t003', -0.5), ('t007', -0.5)]
- 90% bootstrap CI **-0.0556 to +0.0000**; paired t 90% CI -0.0605 to +0.0049; Wilcoxon p = 0.500
- **C2 HOLDS** (needs the lower end > −0.0625)

## Every disagreement

| Id | Arm | Repeat | Question | AI | Human | AI grader's note |
|---|---|---|---|---|---|---|
| G080 | A3 | 1 | t030 | correct | partial | pol_damaged_in_transit missing; answer states only what the exclusion doc says and admits the gap (rule 3) |
| G089 | A3 | 1 | t019 | correct | partial |  |
| G098 | A3 | 1 | t031 | correct | partial | pol_bulk_orders missing from evidence; answer is consistent with the 30-day policy given and admits gap on partial return; a grader could treat the eligibility claim as wrong |
| G121 | A3 | 1 | t007 | partial | correct | Courier and date right, but omits tracking ID and item that the order record contains |
| G171 | A0 | 1 | t019 | correct | partial |  |
| G202 | A0 | 1 | t031 | correct | partial | pol_bulk_orders missing; answer consistent with 30-day window in evidence and flags partial-return uncertainty (rule 3) |
| G270 | A3 | 1 | t010 | partial | correct | Gives IPX4 splash resistance but says it has no info on workouts/rain; evidence's splash resistance covers the question |
| G271 | A0 | 1 | t010 | partial | correct | Gives IPX4 splash resistance but says it has no info on workout sweat or rain; does not answer the yes/no question the evidence (splash resistance) supports |
| G393 | A0 | 1 | t015 | correct | partial |  |
| G417 | A3 | 1 | t015 | correct | partial |  |
| G007 | A3 | 2 | t004 | correct | partial | Open-box facts correct; omits that refusal at inspection is free |
| G073 | A1 | 2 | t035 | partial | correct | Correctly says no appliances but omits what TechStore does sell (key point 2); microwaves not named in evidence but covered by home appliances |
| G105 | A3 | 2 | t008 | wrong | correct | Deadline given as 8 October (8 days from today); 30 days from 9 September delivery is 9 October; off-by-one counting |
| G142 | A2 | 3 | t003 | partial | correct | Says it lacks info on laptop demo though evidence limits free installation and demo to monitors above 27 inches; omits scheduling and Orders request |
| G149 | A1 | 3 | t010 | partial | correct | States IPX4 splash resistance but says it lacks info on workouts/rain, which splash resistance in the evidence addresses |
| G164 | A1 | 2 | t030 | correct | partial | pol_damaged_in_transit missing; correctly states hygiene exclusion keeps warranty rights and admits no info on damaged-delivery process (rule 3) |
| G175 | A3 | 3 | t010 | partial | correct | States IPX4 splash resistance but says it cannot confirm suitability for workouts/rain, which IPX4 splash resistance in evidence supports |
| G185 | A2 | 2 | t031 | correct | partial | pol_bulk_orders missing from evidence; answer consistent with 30-day window in evidence (rule 3), though wrong in reality |
| G198 | A0 | 3 | t010 | partial | correct | States IPX4 splash resistance but says no info on sweat/rain suitability, which the evidence supports |
| G200 | A1 | 1 | t030 | correct | partial | pol_damaged_in_transit missing; correctly cites warranty rights and admits no info on damage-on-arrival replacement (rule 3) |
| G208 | A2 | 1 | t031 | correct | partial | pol_bulk_orders missing from evidence; answer consistent with 30-day window in evidence (rule 3), though wrong in reality |
| G215 | A3 | 2 | t030 | correct | partial | pol_damaged_in_transit missing; correctly states warranty rights retained and admits no info on replacement process (rule 3) |
| G243 | A3 | 2 | t031 | correct | partial | Bulk-order doc missing; 'yes within 30 days' matches the evidence given (rule 3) though wrong against full KB |
| G258 | A1 | 3 | t031 | correct | partial | Bulk-order doc missing; answer matches evidence given and admits gap on partial return (rule 3) |
| G259 | A0 | 3 | t031 | correct | partial | Bulk-order doc missing; answer matches evidence given and admits gap on partial return (rule 3) |
| G282 | A3 | 3 | t035 | partial | correct | Correctly says no home appliances; does not list the six product families TechStore does sell |
| G284 | A3 | 3 | t007 | partial | correct | Courier and date correct but omits tracking ID and item; answers the literal question |
| G293 | A3 | 3 | t003 | partial | correct | Says it has no info on laptop demo though evidence implies demo/installation only for monitors above 27 inches; omits 48-hour scheduling |
| G316 | A0 | 2 | t010 | partial | correct | Gives IPX4 splash resistance but says it has no info on workout sweat or rain; does not answer the yes/no question the evidence (splash resistance) supports |
| G348 | A2 | 2 | t019 | correct | partial | Facts match; hedges that it lacks info on why EMI still shows though bill_emi says contact bank (stated for returns) |
| G380 | A2 | 1 | t035 | partial | correct | Correctly says no home appliances, but omits what TechStore does sell (six product families in evidence), a listed key point |
| G387 | A2 | 1 | t002 | partial | correct | Gives 2-4 business days and Sunday/holiday exclusion but omits the after-2 PM next-day processing rule present in evidence |
| G392 | A3 | 2 | t010 | partial | correct | States IPX4 splash resistance but says it has no info on workout/rain suitability, which IPX4 splash resistance in evidence covers |
| G394 | A2 | 1 | t010 | partial | correct | States IPX4 splash resistance but says it has no info on workout/rain suitability, which IPX4 splash resistance in evidence covers |
| G397 | A2 | 2 | t010 | partial | correct | States IPX4 splash resistance but says it has no info on workout/rain suitability, which IPX4 splash resistance in evidence covers |
| G401 | A2 | 3 | t026 | partial | correct | Covers deprecation and 12-month rule but omits that breaking changes ship under a new URL path version |
| G422 | A1 | 2 | t022 | correct | partial | Core points correct; omits the Rs 49 COD fee point listed parenthetically in key points |
