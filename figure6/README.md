# Figure 6. Memory capacity, match coverage and head selection

Run `python3 figure6/verify.py` from the repository root. The script uses the Python standard library and the existing [diagnostics](../diagnostics) to verify all three panels.

## Panels (a) and (b)

[capacity_folds.csv](capacity_folds.csv) gives the 243 matched-target runs across nine settings. This study used three initializations, included a candidate of weight 512 and began score fusion at task 2. The heatmap rows use the requested percentage of available matches. Rounding and minimum sample counts can change the realized fraction.

Average folds within each initialization, then average the three initializations within each dataset. The four dataset means carry equal weight in [capacity_macro.csv](capacity_macro.csv). FAA is a percentage and AF is in percentage points. The verifier also compares the dataset means, sample standard deviations and pair counts with [capacity.csv](../diagnostics/capacity.csv).

## Panel (c)

[lambda_boundaries.csv](lambda_boundaries.csv) records five candidate weights shared by all 285 boundaries in the independent-target study with five initializations. Each numeric column marks whether a candidate passed the guard. The selected column contains the chosen weight, or `base` if the learner kept the original head. A zero weight refers to a fitted candidate.

[lambda_pooled.csv](lambda_pooled.csv) uses all 285 boundaries as the denominator for both percentages. Multiple candidates can pass at once. The learner selected a candidate at 265 boundaries and retained the original head at 20. The earlier subset also tested weight 512, which was never selected. The verifier checks task identifiers against [boundary_loss.csv](../diagnostics/boundary_loss.csv) and counts against [policy.csv](../diagnostics/policy.csv).
