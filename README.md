# CRAFT replay data

Data and Python scripts for *Experience Replay with Adaptive Feature Translation for Continual Learning*.

The files support recalculation of Tables 1–3, the learning curves in Figure 3, and the task comparisons in Figure 4 from saved prediction counts and aggregate statistics. All four datasets and all five main initializations are included. A separate memory-capacity study used three initializations.

## Verify the results

Run the following command from the repository root with Python 3.10 or later.

```sh
python3 -I -B verify.py
```

The checks use only the Python standard library, run offline, and leave the input files unchanged. They check file hashes, recompute means and sample standard deviations, compare overlapping results across tables, and check the abstract's two numerical claims. To export fresh Table 1 and Figure 3 CSV files to a separate directory, run `python3 -I -B tables/table1/recompute.py --output rebuilt`.

## Data guide

| Paper result | Inputs | Outputs and checks |
| --- | --- | --- |
| Table 1 and Figure 3 | [585 evaluation records](tables/table1/counts.jsonl) and [study design](tables/table1/study.json) | [52 dataset and method results](tables/table1/main_table_five_seed.csv), [per-seed scores](tables/table1/per_seed_all_methods.csv), [504 curve points](tables/table1/curves.csv) and [individual curves](tables/table1/seeds.csv) |
| Table 2 | [140 seed results](tables/table2/ablation_seeds.csv) | [Seven variants](tables/table2/ablation.csv), including the online-only readout of the same CRAFT checkpoints. Ranks use unrounded means with dense ranking. |
| Table 3 | [Withheld-view groups](tables/table3/view_groups.csv) and [paired prediction counts](tables/table3/replay_counts.csv) | [View prediction and retention](tables/table3/table3.csv). The [calculation notes](tables/table3/README.md) give denominators and aggregation order. |
| Figure 4 | [Counts for independent and matched targets](figure4/counts.json) | [190 earlier-task comparisons](figure4/points.csv). All 15 ETH-80 comparisons coincide at zero and are discussed in the paper. |
| Step assignment and head selection | [Boundary losses](diagnostics/boundary_loss.csv), [step counts](diagnostics/geometry.csv) and [gate and selection counts](diagnostics/policy.csv) | Reassigning step sizes increased fixed-prototype cross-entropy at 284 of 285 boundaries. |
| Additional controls | [Native and pooled encoding](diagnostics/original.csv), [fixed-size batches](diagnostics/fixed_batches.csv) and [memory capacity](diagnostics/capacity.csv) | The capacity file reports the separate three-initialization study with matched targets at 500, 1,500 and 5,000 slots. The ratio field gives the intended fraction of available pairs. |

## Reading the results

- **Final average accuracy (FAA)** is the average final accuracy across tasks, in percent. **Average forgetting (AF)** averages the drop from each earlier task's highest accuracy since acquisition to its final accuracy, in percentage points. Offline joint training has no AF or continual learning curve.
- Average folds within each seed first, then report the mean and sample standard deviation across seeds. Macro results weight the four datasets equally. For each dataset, the abstract compares CRAFT with the highest FAA and the lowest AF among ten replay baselines. The winning baseline may differ by metric. The OCAR implementation uses equal Fisher weights.
- In the files, `independent` denotes CRAFT's independently sampled targets, `correct` uses matched targets, and `margin` denotes the adaptive step. The readouts are `fusion` (online head plus LDA) and `online` (head alone). Positive changes in Figure 4 favor independent targets. In Table 3, the comparator is a fixed half step.
- The [protocol file](tables/table1/study.json) lists seeds, folds, task counts and splits. CORe50-NI uses the two complementary frame halves of the training sessions. The [run index](tables/table1/provenance.json) preserves the available initialization and ordering hashes. A null value indicates an unavailable hash.

## Scope

The release contains derived measurements and statistical verification scripts. The original smallNORB, OpenLORIS-Object, CORe50 and ETH-80 images remain with their respective providers. Repeating training requires those datasets and the training implementation. This archive excludes images, model weights, manuscript files and training logs.
