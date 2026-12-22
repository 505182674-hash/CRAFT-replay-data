"""Recompute Figure 1(b) from pooled per-run counts, averaging folds before seeds."""
import csv
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent
# Each entry gives the seeds, folds per seed, boundaries per run and half-step rate.
PLAN = {
    "smallnorb": ([0, 3, 4, 5, 6], 1, 17, 1.03),
    "openloris": ([0, 3, 4, 5, 6], 1, 11, 1.87),
    "core50": (range(53117, 53122), 2, 7, 13.10),
    "eth80": (range(17, 22), 5, 3, 1.43),
}
GRID = [f"{i / 100:.2f}" for i in range(101)]


def read(name):
    with (ROOT / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks.")
    runs = {}
    for row in read("switch_runs.csv"):
        key = row["dataset"], int(row["seed"]), int(row["fold"])
        series = runs.setdefault(key, {})
        t = row["t"]
        assert t not in series, (key, t)
        series[t] = tuple(int(row[k]) for k in ("boundaries", "eligible", "initial_own", "switches"))
    expected = {(ds, seed, fold) for ds, (seeds, nf, _, _) in PLAN.items()
                for seed in seeds for fold in range(nf)}
    assert set(runs) == expected and len(runs) == 45
    curves = read("switch_curves.csv")
    plotted = {(r["dataset"], r["t"]): r for r in curves}
    assert len(plotted) == len(curves) == 404
    assert sum(series["0.00"][0] for series in runs.values()) == 285
    for (ds, seed, fold), series in runs.items():
        assert set(series) == set(GRID)
        n, eligible, own, zero = series["0.00"]
        assert n == PLAN[ds][2] and eligible >= own > 0 and zero == 0
        prev = 0
        for t in GRID:
            count = series[t][-1]
            assert series[t][:3] == (n, eligible, own) and prev <= count <= own
            prev = count
    for ds, (seeds, nf, _, half_rate) in PLAN.items():
        for t in GRID:
            values = []
            for seed in seeds:
                rows = [runs[ds, seed, fold][t] for fold in range(nf)]
                values.append(mean(100 * switches / own for _, _, own, switches in rows))
            target = plotted[ds, t]
            assert int(target["seeds"]) == len(values) == 5
            assert int(target["folds_per_seed"]) == nf
            for col, value in (("mean_pct", mean(values)), ("sd_pct", stdev(values))):
                assert abs(value - float(target[col])) < 1e-10, (ds, t, col)
            if t == "0.50":
                assert round(mean(values), 2) == half_rate
                print(f"{ds} at t=0.50: {mean(values):.2f}%")
    print("Verified 404 curve points across 45 runs and 285 task boundaries.")


if __name__ == "__main__":
    verify()
