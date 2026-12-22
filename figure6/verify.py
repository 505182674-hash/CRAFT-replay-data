"""Check the two coverage heatmaps and the head-selection panel."""
import csv
import math
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent
FOLDS = {"smallnorb": 1, "openloris": 1, "core50": 2, "eth80": 5}
TASKS = {"smallnorb": 18, "openloris": 12, "core50": 8, "eth80": 4}
WEIGHTS = ("0", "1", "8", "32", "128")


def read(path, header=None):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if header:
            assert reader.fieldnames == header.split(), path.name
        return list(reader)


def equal(a, b):
    assert math.isclose(float(a), float(b), abs_tol=1e-10, rel_tol=1e-10), (a, b)


def capacity(diag):
    rows = read(ROOT / "capacity_folds.csv",
                "dataset capacity coverage_pct seed fold FAA AF used_pairs available_pairs")
    shown = read(ROOT / "capacity_macro.csv", "capacity coverage_pct FAA_mean AF_mean")
    reference = read(diag / "capacity.csv")
    assert (len(rows), len(shown), len(reference)) == (243, 9, 36)
    settings = set(product((500, 1500, 5000), (25, 50, 100)))
    reports = {(r["dataset"], int(r["capacity"]), 100 * float(r["ratio"])): r
               for r in reference}
    assert len(reports) == len(reference)
    assert {(int(r["capacity"]), int(r["coverage_pct"])) for r in shown} == settings
    for cell in shown:
        cap, pct = int(cell["capacity"]), int(cell["coverage_pct"])
        averages = defaultdict(list)
        for ds, nfolds in FOLDS.items():
            group = [r for r in rows if r["dataset"] == ds
                     and (int(r["capacity"]), int(r["coverage_pct"])) == (cap, pct)]
            recorded = reports[ds, cap, pct]
            seeds = defaultdict(list)
            for row in group:
                assert 0 < int(row["used_pairs"]) <= int(row["available_pairs"])
                seeds[row["seed"]].append(row)
            assert len(seeds) == 3
            for parts in seeds.values():
                assert sorted(int(r["fold"]) for r in parts) == list(range(nfolds))
            used = sum(int(r["used_pairs"]) for r in group)
            available = sum(int(r["available_pairs"]) for r in group)
            assert used == int(recorded["used_pairs"])
            assert available == int(recorded["available_pairs"])
            equal(used / available, recorded["actual_fraction"])
            for metric in ("FAA", "AF"):
                scores = [mean(float(r[metric]) for r in parts) for parts in seeds.values()]
                equal(mean(scores), recorded[metric + "_mean"])
                equal(stdev(scores), recorded[metric + "_sd"])
                averages[metric].append(mean(scores))
        for metric, values in averages.items():
            equal(mean(values), cell[metric + "_mean"])


def selection(diag):
    rows = read(ROOT / "lambda_boundaries.csv", "dataset seed fold boundary selected 0 1 8 32 128")
    shown = read(ROOT / "lambda_pooled.csv",
                 "weight boundaries admitted admitted_pct selected selected_pct")
    assert len(rows) == 285 and tuple(r["weight"] for r in shown) == WEIGHTS
    # This file uses one-based task numbers. The loss diagnostic uses zero-based indices.
    def keys(records, offset):
        return {(r["dataset"], r["seed"], int(r["fold"]), int(r["boundary"]) + offset)
                for r in records}

    reference = read(diag / "boundary_loss.csv")
    assert len(reference) == len(keys(rows, 0)) == len(rows)
    assert keys(rows, 0) == keys(reference, 1)
    for row in rows:
        assert all(row[w] in {"0", "1"} for w in WEIGHTS)
        eligible = {w for w in WEIGHTS if row[w] == "1"}
        assert row["selected"] in (eligible or {"base"})
    policy = [r for r in read(diag / "policy.csv") if r["arm"] == "independent"]
    assert len(policy) == 5 and {p["dataset"] for p in policy} == set(FOLDS) | {"pooled"}
    for p in policy:
        ds = p["dataset"]
        group = rows if ds == "pooled" else [r for r in rows if r["dataset"] == ds]
        if ds != "pooled":
            assert len(group) == 5 * FOLDS[ds] * (TASKS[ds] - 1)
            assert len({r["seed"] for r in group}) == 5
        assert len(group) == int(p["boundaries"])
        assert sum(r["selected"] != "base" for r in group) == int(p["admitted"])
    for r in shown:
        weight = r["weight"]
        admitted = sum(int(x[weight]) for x in rows)
        selected = sum(x["selected"] == weight for x in rows)
        assert int(r["boundaries"]) == len(rows)
        assert (admitted, selected) == (int(r["admitted"]), int(r["selected"]))
        equal(100 * admitted / len(rows), r["admitted_pct"])
        equal(100 * selected / len(rows), r["selected_pct"])
    assert sum(r["selected"] == "base" for r in rows) == 20


def verify(diag=ROOT.parent / "diagnostics"):
    if not __debug__:
        raise RuntimeError("Run without -O so the numerical checks are enabled.")
    capacity(diag)
    selection(diag)
    print("Figure 6 verified. 243 matched-target runs, 9 cells per heatmap "
          "and 285 head-selection decisions agree with the diagnostics.")


if __name__ == "__main__":
    verify()
