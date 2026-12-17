# Reproducible low-rank Half clone runtime

`half_clone2833` builds the complete 2,833-function native HIA runtime from a
checkout and the fixed compiler and Image16 linker. It reconstructs the original
2774 source snapshot, runs the original 2806, 2832 and 2833 composers, and checks
each complete source inverse before compiling all 55 units. No separately
retained parent directory is required.

```sh
make rankn-runtime RANKN_PROFILE=half_clone2833 \
  RANKN_COMPILER=/absolute/path/to/stack-module-compiler \
  RANKN_LINKER=/absolute/path/to/generator-session-linker-image16 \
  RANKN_OUTPUT=/absolute/path/to/new-half-clone-build
```

Source and build identities:

| Item | SHA-256 |
| --- | --- |
| Complete HIA source | `ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820` |
| Partition manifest | `8efd1640f174ff06209bb5e3481956bc880f8c6811d2c0c15d0a82a93ed50d61` |
| Native executable | `a3d3de65a0f3b092b297a998f2ecfc02f2fcc8a3fb6da99542561576e13f13ec` |

The exact executable passed the original 108 low-rank Half/BFloat16 clone
cases, including four backward calls, gradient clearing, held old gradients,
retained intermediate gradients, and public graph release. The original strict
comparison checks fourteen Tensor fields, raw values and storage bytes, identity
relationships, and complete native Owner observations. See the retained
[actual outcome](../../../reports/half_clone2833_unified_v1/strict108-original-outcome.json)
and [unified build qualification](../../../reports/half_clone2833_unified_v1/qualification.json).

These 108 cases use their declared contiguous layouts. Noncontiguous leaf and
retained-gradient layout behavior requires its own native qualification; it is
not implied by this build profile. The broader rank-N and F64 successor source
lines also retain their separate qualifications. The existing build default is
unchanged.

The original source-entry controls run with:

```sh
python3 -I -S -B tests/rankn_current/check_profiles.py \
  --profile half_clone2833 --output /absolute/path/to/new-profile-controls
```

They reject changed snapshot dispatch, changed profile bytes, an unknown
profile, an unrecognized tool, and reuse of an existing output directory.
