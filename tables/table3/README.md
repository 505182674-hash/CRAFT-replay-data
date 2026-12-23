# Table 3 · Withheld-view prediction and task retention

Run `python3 -I -B verify.py` in this directory with Python 3.10 or newer. The script uses the standard library, prints the table and checks 30 means and 24 sample standard deviations against `table3.csv` to within 1e-10. It also checks the two rates quoted in the text for CORe50-NI and full-pool sampling.

## Inputs

- `view_groups.csv` contains 7,625 groups covering 710,686 withheld pairs across 285 task boundaries. Each group identifies a dataset, seed, outer fold, boundary, held-out partition and source task. The four squared-error sums (SSE) cover zero displacement, a fixed half step, CRAFT and the half step using the full target pool.
- `replay_counts.csv` records the number of evaluated examples and the two methods’ correct predictions for each task seen at each stage. It covers 45 paired runs across four datasets, five initializations per dataset and all outer folds. Both methods use fused predictions.
- `table3.csv` contains the unrounded reference values. The column prefix `margin` refers to CRAFT.

## Calculations

For each run, pool error sums across groups and compute the percentage reduction relative to zero displacement. Both switch rates use the number of examples initially nearest to their own class prototype as the denominator. The first counts examples that switch to another class after a half step. The second counts those switches for which the half step also predicts the withheld feature more closely than CRAFT. The conditional rate quoted for CORe50-NI uses only switches as its denominator.

FAA averages final accuracy across all tasks. AF averages the decline from peak to final accuracy over earlier tasks, tracking each task from its arrival. The last two columns give CRAFT minus half step for FAA and half step minus CRAFT for AF in percentage points. Average outer folds within each seed, then report the mean and sample standard deviation over seeds. The macro row weights datasets equally.

These aggregate inputs support recomputation of reported statistics. Repeating model training or measuring per-example feature distances requires the underlying datasets and model outputs.
