"""Recompute the published statistics and check that related panels agree."""
import csv
import hashlib
import subprocess
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O so the numerical checks are enabled.")
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    for script in ("tables/table1/recompute.py", "tables/table2/verify.py", "tables/table3/verify.py",
                   "figure1/verify.py", "figure4/verify.py", "figure5/verify.py",
                   "figure6/verify.py", "figure7/verify.py", "diagnostics/verify.py"):
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / script)], check=True)
    t1 = read("tables/table1/main_table_five_seed.csv")
    t2 = read("tables/table2/ablation.csv")
    t3 = read("tables/table3/table3.csv")
    gains, reductions = [], []
    for ds in ("smallnorb", "openloris", "core50", "eth80"):
        main = {r["method"]: r for r in t1 if r["dataset"] == ds}
        abl = {r["variant"]: r for r in t2 if r["dataset"] == ds}
        geom = next(r for r in t3 if r["dataset"] == ds)
        others = [r for name, r in main.items() if name not in {"Fine-tuning", "Joint", "CRAFT"}]
        assert len(others) == 10
        for metric, col, sign in [("FAA", "FAA_gain", 1), ("AF", "AF_reduction", -1)]:
            m = float(main["CRAFT"][metric])
            assert abs(m - float(abl["CRAFT"][metric])) < 1e-10
            diff = sign * (m - float(abl["Fixed half step"][metric]))
            assert abs(diff - float(geom[col])) < 1e-10
        gains.append(float(main["CRAFT"]["FAA"]) - max(float(r["FAA"]) for r in others))
        reductions.append(min(float(r["AF"]) for r in others) - float(main["CRAFT"]["AF"]))
    assert (round(mean(gains), 2), round(mean(reductions), 2)) == (3.60, 1.48)
    print("Tables agree. Mean FAA gain 3.60 pp and AF reduction 1.48 pp versus the best replay baseline per metric and dataset.")


if __name__ == "__main__":
    verify()
