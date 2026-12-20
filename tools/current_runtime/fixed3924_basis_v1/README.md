# Build the public F64 candidates from a clean checkout

These standalone targets automatically recover the exact fixed 3924 basis and
complete aggregate from the content already published in this repository. No
old temporary directory, manually supplied BASIS, aggregate path or network
download is needed. The native toolchain requires Linux on x86-64. Use Python
with assertions enabled; the commands supply the original isolation flags.

From the repository root, choose a fresh output directory and run one command:

```sh
make -f tools/current_runtime/fixed3924_basis_v1/Makefile.inc \
  native-f64-matmul-checkout-reproduce \
  HT_F64_MATMUL_CHECKOUT_OUTPUT=/absolute/fresh/f64-matmul
```

This restores the basis, stages the complete original 182-input public entry,
runs its unchanged full source chain, performs both fresh 31-unit cold builds,
checks all 34 paired products, and executes its original 363 finite regressions.
For the preceding F64 strided candidate and its original 345 regressions:

```sh
make -f tools/current_runtime/fixed3924_basis_v1/Makefile.inc \
  native-f64-strided-checkout-reproduce \
  HT_F64_STRIDED_CHECKOUT_OUTPUT=/absolute/fresh/f64-strided
```

The corresponding `native-f64-matmul-checkout-build` and
`native-f64-strided-checkout-build` targets perform the same source and cold-pair
gates without the optional finite regressions. `HT_FIXED3924_PYTHON` selects the
Python executable. `HT_FIXED3924_WORKERS` accepts the original values 1 through 4.
Existing output directories are refused so incomplete attempts remain visible.

The direct Python equivalent is:

```sh
python3 -I -S -B tools/current_runtime/fixed3924_basis_v1/run.py \
  --entry f64-matmul --output /absolute/fresh/f64-matmul --reproduce
```

## Restoration and execution

`restore.py` checks all 1,241 published transport parts, the whole compressed
archive and raw tar, its complete manifest, and every one of the 429 unique
content blobs. It restores 69 files, totaling 68,536,711 bytes: the 31 original
HIA source/object pairs, both native tools, projected runtime, native image,
manifest, completed first-build record, and full HIA aggregate. Every restored
byte and original mode is checked. Their filesystem identities are newly
recorded. Restoration itself runs no native tools, Torch or network requests.

The source archive retains its actual failed outer-entry outcome. Its completed
first cold supplies fixed bytes only. Restoration grants no old native, paired
or public qualification; the delegated public entry earns its own result by
executing every original source and cold-build gate on the new paths.

The wrapper stages all 168 or 182 pinned entry inputs and the unchanged profile
under `frozen-repository`. The complete original root Makefile is included as a
frozen input because the original profiles pin those bytes. The checkout root
Makefile, existing public entry files and profiles are never edited. New targets
are invoked through this standalone Makefile.inc.

After restoration, the wrapper replaces its process with the original entry.
There is no added total native timeout. All original per-stage and per-tool
limits remain in that entry. `wrapper-prepared.json` records the exact handoff;
`restored/report.json` records restoration and new identities; `build/report.json`
and the full phase controls contain the actual public build outcome.

To restore only the fixed input closure:

```sh
make -f tools/current_runtime/fixed3924_basis_v1/Makefile.inc \
  native3924-restore-basis HT_FIXED3924_OUTPUT=/absolute/fresh/basis
```

The 3844 default is unchanged. These finite CPU candidates do not claim full
PyTorch compatibility, production qualification or original35 qualification.
All 17 project gates remain HOLD.
