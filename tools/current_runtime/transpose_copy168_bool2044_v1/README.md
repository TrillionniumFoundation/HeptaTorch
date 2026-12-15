# Bool transpose-copy correction for the 2044 candidate

This is a single-function successor of the corrected automatic-gradient source
(6,412,437 bytes; SHA256 c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26).
Only rankn_transpose_copy_dense changes. The other 2,043 full function bodies,
including the automatic-gradient caller and all explicit VJP paths, are identical.

The public transpose domain admits dtypes 0, 1, 2, 4, 5 and 6. Only Bool has
element width 1 in this domain. After the original element copy, the new block
stores 0 for a zero Bool byte and 1 for every nonzero byte in the fresh output.
Empty tensors use the original early return. Geometry, Version, source storage,
handle publication and all Owner rollback/release paths remain unchanged.

The original comparison records 480 differences across ten nonempty Bool cases:
240 logical and 240 physical byte fields. Empty Bool cases 37 and 49 match.
The historical plan retains its original raw-copy expectations; the successor
native model derives canonical Bool output expectations explicitly. The strict
17-field reader continues to compare actual observations directly.

compose.py --parent FROZEN_C068_SOURCE --output NEW_SOURCE --report NEW_REPORT
reproduces the full candidate and all retained-body identities.
tools/ci/transpose_bool2044_cold_discovery_v1/build.py accepts only the dense-body
change, then compiles 37 fresh objects and one link and binds 117 artifacts.

Status: frozen source and reversible derivations only. The V8 recipe checker
reconstructed all 72 legacy outputs and changed precisely the ten Bool outputs.
No Python parser, compiler or native gate has run for this candidate.
New ELF identity and new native results remain unbound.
