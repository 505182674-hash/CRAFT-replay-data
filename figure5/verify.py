"""Verify the two projections, shared display mask and highlights in Figure 5."""
import csv
from collections import Counter
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks.")
    with (ROOT / "feature_points.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 705
    side = {"Mobile phone": -1, "Remote control": 1}
    shown = Counter()
    fixed = Counter()
    adaptive = stationary = shortened = 0
    for i, row in enumerate(rows, 1):
        label = row["label"]
        sign = side[label]
        step = float(row["step"])
        assert 0 <= step <= 0.5
        # The fixed point is halfway along the shared displacement.
        for axis in ("x", "y"):
            start, half, craft = (float(row[prefix + "_" + axis])
                                  for prefix in ("before", "fixed", "craft"))
            assert all(map(isfinite, (start, half, craft)))
            assert abs(craft - (start + 2 * step * (half - start))) < 1e-10, (i, axis)
        x0, xh, xc = (sign * float(row[k]) for k in ("before_x", "fixed_x", "craft_x"))
        assert x0 != 0 and xh != 0 and xc != 0
        own = x0 > 0
        crossed = own and xh < 0
        moved_out = own and xc < 0
        assert row["initial_own"] == str(own), i
        assert row["fixed_crossing"] == str(crossed), i
        assert row["craft_crossing"] == str(moved_out), i
        if own:
            shown[label] += 1
            adaptive += moved_out
        if crossed:
            fixed[label] += 1
            stationary += step == 0
            shortened += 0 < step < 0.5
    assert shown == {"Mobile phone": 298, "Remote control": 309}
    assert sum(shown.values()) == 607
    assert fixed == {"Remote control": 28}
    assert (stationary, shortened, adaptive) == (9, 19, 0)
    print("Verified 705 projected records, 607 shown, 28 fixed-step crossings "
          "and 0 CRAFT crossings (19 shorter positive steps and 9 zero steps).")


if __name__ == "__main__":
    verify()
