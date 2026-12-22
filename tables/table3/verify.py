"""Reconstruct the six Table 3 columns and two accompanying rates."""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from math import isclose, isfinite
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent
# Tasks, seeds, number of outer folds
DESIGN = {
    "smallnorb": (18, [0, 3, 4, 5, 6], 1),
    "openloris": (12, [0, 3, 4, 5, 6], 1),
    "core50": (8, [53117, 53118, 53119, 53120, 53121], 2),
    "eth80": (4, [17, 18, 19, 20, 21], 5),
}
COLUMNS = (
    "half_reduction", "margin_reduction", "half_nearest_loss",
    "half_closer_and_lost", "FAA_gain", "AF_reduction",
)


def load(filename):
    with (ROOT / filename).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def grouped(filename):
    by_run = defaultdict(list)
    for r in load(filename):
        by_run[r["dataset"], int(r["seed"]), int(r["fold"])].append(r)
    return by_run


def view_metrics(records, tasks):
    """Pool magnitudes and counts within one outer fold before taking ratios."""
    seen = set()
    sse = [0.] * 4
    initial = switched = closer = 0
    for r in records:
        b, h, source = (int(r[k]) for k in ("boundary", "hidden_fold", "source_task"))
        assert 1 <= b < tasks and 0 <= h < 5 and (b, h, source) not in seen
        seen.add((b, h, source))
        for i, rule in enumerate(("zero", "half", "craft", "full_pool_half")):
            x = float(r[rule + "_sse"])
            assert isfinite(x) and x >= 0
            sse[i] += x
        n, c, l, q = (int(r[k]) for k in ("n", "initially_correct", "switched", "closer_and_switched"))
        assert 0 <= q <= l <= c <= n
        initial += c
        switched += l
        closer += q
    for b in range(1, tasks):
        for h in range(5):
            assert sum(k[:2] == (b, h) for k in seen) == b
    zero, half, craft, full_pool = sse
    return {
        "half_reduction": 100 * (1 - half / zero),
        "margin_reduction": 100 * (1 - craft / zero),
        "half_nearest_loss": 100 * switched / initial,
        "half_closer_and_lost": 100 * closer / initial,
        "full_pool_reduction": 100 * (1 - full_pool / zero),
        "conditional_closer": 100 * closer / switched if switched else None,
    }


def replay_metrics(records, tasks):
    """Compute per-task peak-to-final forgetting from acquisition through the final stage."""
    pairs = {}
    sizes = {}
    for r in records:
        stage, task, n = (int(r[k]) for k in ("stage", "task", "n"))
        hit = [int(r[k]) for k in ("craft_correct", "half_correct")]
        assert 1 <= task <= stage <= tasks and (stage, task) not in pairs
        assert n > 0 and sizes.setdefault(task, n) == n and all(0 <= x <= n for x in hit)
        pairs[stage, task] = [Fraction(100 * x, n) for x in hit]
    assert len(pairs) == tasks * (tasks + 1) // 2
    def performance(column):
        finals = [pairs[tasks, t][column] for t in range(1, tasks + 1)]
        drops = [max(pairs[k, t][column] for k in range(t, tasks + 1)) - finals[t - 1]
                 for t in range(1, tasks)]
        return mean(finals), mean(drops)
    craft_faa, craft_af = performance(0)
    half_faa, half_af = performance(1)
    return {"FAA_gain": craft_faa - half_faa, "AF_reduction": half_af - craft_af}


def reconstruct():
    views = grouped("view_groups.csv")
    replay = grouped("replay_counts.csv")
    expected = {(d, s, f) for d, (_, seeds, folds) in DESIGN.items()
                for s in seeds for f in range(folds)}
    assert views.keys() == replay.keys() == expected
    assert sum(int(r["n"]) for rows in views.values() for r in rows) == 710686
    summaries = {}
    for d, (tasks, seeds, folds) in DESIGN.items():
        by_seed = defaultdict(list)
        for s in seeds:
            fold_rows = []
            for f in range(folds):
                metrics = view_metrics(views[d, s, f], tasks)
                metrics.update(replay_metrics(replay[d, s, f], tasks))
                fold_rows.append(metrics)
            for name in COLUMNS + ("full_pool_reduction", "conditional_closer"):
                if name == "conditional_closer" and d != "core50":
                    continue
                by_seed[name].append(float(mean(r[name] for r in fold_rows)))
        summaries[d] = {k: mean(values) for k, values in by_seed.items()}
        summaries[d].update({k + "_SD": stdev(by_seed[k]) for k in COLUMNS})
    summaries["macro"] = {k: mean(summaries[d][k] for d in DESIGN)
                          for k in COLUMNS + ("full_pool_reduction",)}
    return summaries


def display(v):
    return str(Decimal(str(round(v, 11))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def main():
    if not __debug__:
        raise SystemExit("Run Python without -O so numerical checks are enabled.")
    summaries = reconstruct()
    refs = list(load("table3.csv"))
    assert [r["dataset"] for r in refs] == list(summaries)
    print("Dataset | Half step | CRAFT | Switch | Closer with switch | Delta FAA | Delta AF")
    for row in refs:
        d = row["dataset"]
        values = summaries[d]
        cells = [d]
        for k in COLUMNS:
            assert isclose(values[k], float(row[k]), rel_tol=0, abs_tol=1e-10), (d, k)
            cell = display(values[k])
            if d != "macro":
                sd = k + "_SD"
                assert isclose(values[sd], float(row[sd]), rel_tol=0, abs_tol=1e-10), (d, sd)
                cell += " ± " + display(values[sd])
            cells.append(cell)
        print(" | ".join(cells))
    conditional = display(summaries["core50"]["conditional_closer"])
    full_pool = display(summaries["macro"]["full_pool_reduction"])
    assert conditional == "87.82" and full_pool == "8.90"
    print(f"CORe50-NI, closer given a switch: {conditional}%")
    print(f"Full-pool half-step error reduction, macro mean: {full_pool}%")
    print("Verified 30 means and 24 sample standard deviations.")


if __name__ == "__main__":
    main()
