"""Check the seven ablations, sample SDs, macro averages and unrounded ranks."""
import csv
import json
from decimal import Decimal
from math import isclose
from pathlib import Path
from statistics import mean, stdev

BASE = Path(__file__).resolve().parent
STREAMS = json.loads((BASE.parent / "table1/study.json").read_text())["streams"]


def read_csv(name):
    with (BASE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check():
    rows = read_csv("ablation.csv")
    seeds = read_csv("ablation_seeds.csv")
    by_key = {(r["variant"], r["dataset"]): r for r in rows}
    variants = list(dict.fromkeys(r["variant"] for r in rows))
    assert len(rows) == len(by_key) == 35 and len(variants) == 7
    assert len(seeds) == 140
    for v in variants:
        for d in [*STREAMS, "macro"]:
            ref = by_key[v, d]
            for field in ("FAA", "AF"):
                if d == "macro":
                    avg = mean(float(by_key[v, k][field]) for k in STREAMS)
                else:
                    group = [r for r in seeds if r["dataset"] == d and r["arm"] == ref["arm"]
                             and r["mode"] == ref["mode"]]
                    assert sorted(int(r["seed"]) for r in group) == sorted(STREAMS[d]["seeds"])
                    scores = [float(r[field]) for r in group]
                    avg = mean(scores)
                    assert isclose(stdev(scores), float(ref[field + "_SD"]), abs_tol=1e-10, rel_tol=0)
                assert isclose(avg, float(ref[field]), abs_tol=1e-10, rel_tol=0)
                levels = sorted({Decimal(by_key[other, d][field]) for other in variants},
                                reverse=field == "FAA")
                assert levels.index(Decimal(ref[field])) + 1 == int(ref[field + "_rank"])
    print("Verified seven ablations, 140 seed results, 70 means, 56 sample SDs and all ranks.")


if __name__ == "__main__":
    check()
