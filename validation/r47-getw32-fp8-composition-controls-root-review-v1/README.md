# Getter32 + FP8 exact composition component

The implementation is in `tools/current_runtime/getw32_fp8_exact_composition_r47_v1`. Root read all 28 original Git blobs, verified the closed package and all 21 embedded control identities, and independently checked every getter25/getter7/FP8 full-body specification against the existing published versions.

All 32 getter functions are disjoint from FP8's seven modified functions and one new helper. The three shared physical units have no getter import/export edits. Each of the 32 original getter bodies matches its individually named entry in the original 36-row P8 table. The original P8 implementation and table remain unchanged.

The module implements full 110-file composition in both orders and complete inverses to the getter32 corner, FP8 corner and ef9b parent. Physical structural gates retain all 64 units, original 14 limits, complete ABI/dependency checks, SSA slot 2047, declaration uniqueness and reachable CFGs. The explicit semantic view reverses only the 32 frozen getter bodies and must equal the independently composed whole FP8 runtime; all 4,428 other bodies remain unchanged from the joint physical candidate.

This commit publishes reviewed implementation and controls. The full-runtime/110-file composition and its original-budget execution are still pending at this checkpoint. It does not include high-complex Owner38 or transfer model, SOURCE, compiler or native qualification from either parent.
