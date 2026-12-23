"""Recompute both timing panels from the 25 reruns without changing files."""
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
# Task count, run count, displayed median seconds and displayed median share.
CHECKS = {
    "smallnorb": (18, 2, "1.00", "14.7"),
    "openloris": (12, 2, "1.02", "1.8"),
    "core50": (8, 6, "0.95", "2.8"),
    "eth80": (4, 15, "0.39", "12.1"),
}


def read(file, header):
    with (ROOT / file).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == header.split(), file
        return list(reader)


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O so the numerical checks are enabled.")
    runs = read("runs.csv", "dataset run_id n_tasks native_loop_seconds peak_allocated_bytes")
    rows = read("boundaries.csv", "dataset run_id task eligible fit_seconds")
    results = read("summary.csv", "dataset n_boundaries n_runs median_seconds median_share_pct")
    assert (len(runs), len(rows)) == (25, 143)
    assert [r["dataset"] for r in results] == list(CHECKS)
    metadata = {r["run_id"]: r for r in runs}
    assert len(metadata) == len(runs)
    by_run = {key: {} for key in metadata}
    for row in rows:
        key, task = row["run_id"], int(row["task"])
        assert metadata[key]["dataset"] == row["dataset"] and task not in by_run[key], key
        fit = float(row["fit_seconds"])
        assert int(row["eligible"]) > 0 and math.isfinite(fit) and fit > 0, key
        by_run[key][task] = fit

    seconds, shares = defaultdict(list), defaultdict(list)
    for key, run in metadata.items():
        dataset, fits = run["dataset"], by_run[key]
        assert int(run["n_tasks"]) == CHECKS[dataset][0]
        assert set(fits) == set(range(2, int(run["n_tasks"]) + 1)), key
        loop = float(run["native_loop_seconds"])
        total = math.fsum(fits.values())
        assert math.isfinite(loop) and 0 < total <= loop, key
        seconds[dataset].extend(fits.values())
        shares[dataset].append(100 * total / loop)
    peaks = [int(run["peak_allocated_bytes"]) for run in runs]
    assert min(peaks) > 0 and max(peaks) == 354337792
    for result in results:
        ds = result["dataset"]
        tasks, n, shown_time, shown_pct = CHECKS[ds]
        assert len(seconds[ds]) == int(result["n_boundaries"]) == (tasks - 1) * n
        assert len(shares[ds]) == int(result["n_runs"]) == n
        time, pct = median(seconds[ds]), median(shares[ds])
        assert math.isclose(time, float(result["median_seconds"]), rel_tol=1e-12)
        assert math.isclose(pct, float(result["median_share_pct"]), rel_tol=1e-12)
        assert (format(time, ".2f"), format(pct, ".1f")) == (shown_time, shown_pct)
    print("Figure 7 verified. 143 boundary times and 25 run shares. "
          f"Peak allocated memory {max(peaks) / 2**20:.0f} MiB.")


if __name__ == "__main__":
    verify()
