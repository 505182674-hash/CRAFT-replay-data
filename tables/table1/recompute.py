"""Reconstruct Table 1 and learning curves from integer counts, using only Python 3."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean, stdev
import argparse
import csv
import json
import math

BASE = Path(__file__).resolve().parent


def read_csv(fname):
    with fname.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def put_csv(fname, records):
    with fname.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


def numeric_match(a, b):
    return (a in ("",None) and b in ("",None)) or (
        a not in ("",None) and b not in ("",None) and math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-10)
    )


def compare(path, records, key_fields, value_fields):
    reference = read_csv(path)
    def indexed(rows):
        out = {tuple(str(x[k]) for k in key_fields):x for x in rows}
        assert len(out) == len(rows), f"Duplicate rows in {path.name}"
        return out
    left, right = indexed(records), indexed(reference)
    assert left.keys() == right.keys(), f"Keys differ in {path.name}"
    for key in left:
        for v in value_fields:
            assert numeric_match(left[key][v],right[key][v]),(path.name,key,v,left[key][v],right[key][v])


def score(record, task_count):
    sizes = record["task_denominators"]
    hits = record["correct_counts"]
    joint = record["arm"] == "joint"
    assert len(sizes) == task_count and all(type(n) is int and n > 0 for n in sizes)
    assert len(hits) == (1 if joint else task_count)
    for row in hits:
        assert len(row) == task_count and all(type(c) is int and 0 <= c <= n for c,n in zip(row,sizes))
    matrix = [tuple(Fraction(100*c,n) for c,n in zip(r,sizes)) for r in hits]
    final = matrix[-1]
    faa = mean(final)
    if joint:
        return faa, None, None
    af = mean(max(row[j] for row in matrix[j:])-final[j] for j in range(task_count-1))
    curve = tuple(mean(row[:k]) for k,row in enumerate(matrix,start=1))
    assert curve[-1] == faa
    return faa, af, curve


def calculate(path, destination=None, check=True):
    config = json.loads((path/"study.json").read_text())
    ds, methods = config["streams"], config["methods"]
    sources = json.loads((path/"provenance.json").read_text())
    rows = [json.loads(l) for l in (path/"counts.jsonl").read_text().splitlines() if l.strip()]
    data = {}
    for r in rows:
        k = r["arm"],r["dataset"],r["seed"],r["fold"]
        assert k not in data and r["source_id"] in sources
        data[k] = score(r, ds[r["dataset"]]["tasks"])
    expected = {(a,d,s,f) for a in methods for d,p in ds.items() for s in p["seeds"] for f in p["folds"]}
    assert data.keys() == expected and len(data)==len(sources)==585
    assert sum(k[0]!="independent" for k in data)==540
    per_seed, summary, curve_seed, curves = [], [], [], []
    for arm, entry in methods.items():
        for d,p in ds.items():
            values=[]
            for seed in p["seeds"]:
                folds = [data[arm,d,seed,f] for f in p["folds"]]
                faa = mean(t[0] for t in folds)
                af = None if arm=="joint" else mean(t[1] for t in folds)
                points = None if arm=="joint" else tuple(mean(x) for x in zip(*(t[2] for t in folds)))
                if points is not None:
                    assert points[-1]==faa
                    curve_seed.extend(dict(dataset=d,method=entry["name"],seed=seed,stage=i,accuracy=float(v)) for i,v in enumerate(points,1))
                values.append((faa,af,points))
                per_seed.append(dict(method=arm,dataset=d,seed=seed,FAA=float(faa),AF=None if af is None else float(af)))
            accs,afs,points = zip(*values)
            summary.append(dict(method=entry["name"],source=entry["source"],dataset=d,n=len(accs),
                                FAA=float(mean(accs)),FAA_sd=stdev(accs),
                                AF=None if arm=="joint" else float(mean(afs)),AF_sd=None if arm=="joint" else stdev(afs)))
            if arm!="joint":
                for i,x in enumerate(zip(*points),1):
                    curves.append(dict(dataset=d,method=entry["name"],stage=i,mean=float(mean(x)),sd=stdev(x)))
    assert len(per_seed)==260 and len(summary)==52 and len(curve_seed)==2520 and len(curves)==504
    if check:
        compare(path/"per_seed_all_methods.csv",per_seed,("method","dataset","seed"),("FAA","AF"))
        compare(path/"main_table_five_seed.csv",summary,("method","source","dataset"),("n","FAA","FAA_sd","AF","AF_sd"))
        compare(path/"seeds.csv",curve_seed,("method","dataset","seed","stage"),("accuracy",))
        compare(path/"curves.csv",curves,("method","dataset","stage"),("mean","sd"))
    if destination:
        destination.mkdir(parents=True,exist_ok=True)
        for name, content in (("per_seed_all_methods.csv",per_seed),("main_table_five_seed.csv",summary),
                              ("seeds.csv",curve_seed),("curves.csv",curves)):
            put_csv(destination/name,content)
    return summary,per_seed,curves,curve_seed


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,help="Optional directory for the recomputed CSV files")
    args=ap.parse_args()
    if not __debug__:
        raise RuntimeError("Run Python with assertions enabled (omit -O).")
    pinned=json.loads((BASE/"checksums.json").read_text())
    for name,expected in pinned.items():
        assert sha256((BASE/name).read_bytes()).hexdigest()==expected,name
    calculate(BASE,args.output)
    print("Verified 540 baseline and 45 CRAFT trajectories, 260 seed scores, 52 table entries, and 504 curve points.")


if __name__=="__main__":
    main()
