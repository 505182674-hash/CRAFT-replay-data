# Figure 1(b) · Nearest-prototype switches

Run `python3 -IB verify.py` to check all 404 means and sample standard deviations in `switch_curves.csv` from the integer counts in `switch_runs.csv`. Python's standard library is sufficient.

For each dataset, seed and fold, the counts pool training feature occurrences over task boundaries. A stored example can contribute at several boundaries. Of the `eligible` occurrences, `initial_own` were initially closest to their own class prototype. At a uniform fraction `t` of the shared displacement, `switches` counts those whose nearest prototype changes among all classes. The sweep holds features and prototypes fixed. Fractions above 0.5 extend beyond the maximum used by CRAFT.

Compute 100 × switches / initial_own per run, average folds within each seed, then take the mean and sample standard deviation across the five seeds. Plot `mean_pct` against `t` for each dataset. These training measurements have a different denominator from the withheld-view results in Table 3.

The check starts with pooled counts. It does not recompute the original feature vectors or include the images from Figure 1(a).
