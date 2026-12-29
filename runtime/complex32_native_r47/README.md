# Complex32 native HIA source

Complete portable source: **82 source files + two 14-file clients**. The HIA
runtime implements tensor calculations; Python clients provide transport,
metadata, errors and warnings. This increment integrates Complex32 allocation,
assignment, packed gradients and Owner handling, with named-view queries,
channels-last/no-grad copies, no-grad fill and corrected allocation warnings.

## Rebuild

Use Python 3.12+ and Linux x86-64 for native construction. Both output directories
must be fresh. The existing driver restores the repository's pinned toolchain.

```sh
make r47-complex32-source HT_R47_COMPLEX32_OUTPUT=/tmp/heptatorch-c32-source
make r47-complex32-native HT_R47_COMPLEX32_OUTPUT=/tmp/heptatorch-c32-native
```

The executable is `native/heptatorch` below the selected output. To use an
existing exact toolchain, invoke `tools/current_runtime/r50.py` with
`--package runtime/complex32_native_r47`, `--output`, `--compiler` and `--linker`.

The independent clean build completed all 64 compilations and the linker in
**66.499 seconds**. It reproduced the exact 16,760,832-byte image, with 16,384
bytes remaining under the unchanged 16 MiB cap. All 110 files and all original
14 limits were checked. Core counts: 4,461 functions, 44,278 blocks and 211,493
instructions.

Both clients pass the selected 24 original cases and complete Owner/replay checks.
The complete **257 Complex32-input cases** produce **153 exact matches and 104
differences per client**, with all five Owner/replay batches complete: 98 failures
are rank-5/6 input admission and six are rank-1 boolean/integer conversions.
These failures remain open for this immutable candidate. Full SOURCE,
original3043 and full PyTorch qualification remain separate unfinished gates.

| Material | SHA256 |
| --- | --- |
| Native image | `83e04701393b98eb0508c4583aafdd7b42d2bea6f56660155e6612f3974668ab` |
| Runtime | `399b8323c3473cc7abab79a7ddb3405c37d954993975787b196b6a04d1cfda71` |
| Source archive | `fe2ff2e0422a1b5a09557caabbb2befa15d71ff6d69874e61b026140ccc89cab` |

The archive contains 32,877,744 source bytes, compressed to 2,558,124 bytes.
`SOURCE_INDEX.json` binds every relative member and expected image.
`PACKAGE_REVIEW.json` binds the export to the original source/build records.
The [clean-build records](../../validation/r47-complex32-portable-native-39d4e389-v1/README.md)
retain complete process results. Page-cache experiments are kept separate;
their timings do not establish resolution of the original query timeout.
