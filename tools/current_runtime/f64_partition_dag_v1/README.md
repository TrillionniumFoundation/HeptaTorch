# F64 partition DAG work

The canonical, merge-ready source capsule is [peer_selection](peer_selection/README.md).
It is pinned to the complete peer R39 runtime and includes the portable root
release fix, logical F64 select/narrow VJPs and shared split/chunk aggregation.
Its standalone v4 image passed 310 distinct observations in 67 clean sessions.
The complete byte inverse restores all 3889 parent functions and 35 parent units.

The top-level `apply.py`, `derive.py`, `delta.json` and `functions/` describe an
earlier independent DAG-admission implementation against the scalar64-SGD
parent. That work identified the original six computed-parent lifecycle failures.
The independent v3/v4 images passed the original 76 lifecycle observations; the
later v5 targeted runner passed 56/60, exposing four gradient Version mismatches
when generic as_strided stood in for narrow. Its retained-intermediate probe
also exposed the logical overlapping-view gradient error. These findings led to
the operation-specific canonical peer capsule. Do not overlay the old complete
DAG delta on the newer peer runtime or count the v5 targeted result as a full
lifecycle rerun.

`release-delta.json` is the portable two-function release correction. Those same
changes are already present in `peer_selection`; applying them twice is neither
required nor supported. Source, image and oracle identities, remaining admission
limits, reproducible commands and joint wire remapping are documented there.
