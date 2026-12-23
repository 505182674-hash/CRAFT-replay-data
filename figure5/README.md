# Figure 5 · Pairwise boundary on CORe50-NI

Run `python3 -IB verify.py` to check `feature_points.csv` with the Python standard library. The file contains all 705 projected features of the two classes with the closest prototypes at the final task boundary of the first initialization and fold.

Each row holds the same example before translation, at the fixed half step and at the CRAFT step. The horizontal coordinate is the signed distance to the bisector, negative on the mobile-phone side and positive on the remote-control side. The vertical coordinate is the first residual principal component after removing the direction between the prototypes. All coordinates use one common basis.

For both panels, select the 607 rows with `initial_own=True`. Plot `fixed_x, fixed_y` for (a) and `craft_x, craft_y` for (b). Use a vertical boundary at zero and the original signed distances as tick labels on an inverse hyperbolic sine scale with linear width 0.18. Highlight the same rows with `fixed_crossing=True` in both panels. The two crossing flags count only points that started on their own side of this pairwise boundary.

The script checks both CRAFT coordinates from the source coordinates, half-step coordinates and step fraction. It recomputes the display mask and crossings from the signed distances. The original 160-dimensional features and the encoder are outside this release.
