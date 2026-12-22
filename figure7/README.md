# Figure 7. Training efficiency

Run `python3 figure7/verify.py` from the repository root. The script checks both panels against [summary.csv](summary.csv) using only the Python standard library.

The 25 runs on a single RTX 4090 belong to a separate timing study. Join [boundaries.csv](boundaries.csv) and [runs.csv](runs.csv) by the anonymous run identifier `run_id`. Task numbers start at 1. Refinement starts after task 2. The column `eligible` counts eligible feature records.

- **Panel (a)** reports the median of all synchronized refinement times in each dataset, in seconds. Each interval starts with feature extraction and includes logging.
- **Panel (b)** reports the median of the individual run percentages within each dataset. For each run, sum its refinement times and divide by the duration of the training loop, including evaluation and checkpointing. Multiply by 100.

The largest recorded peak allocation over all runs was 354,337,792 bytes (338 MiB when rounded).
