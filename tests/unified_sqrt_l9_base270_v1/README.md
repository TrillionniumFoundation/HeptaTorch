# Original 270-case regression on the complete common2019 image

This package executes the entire original 270-case gate on source `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6` and ELF `babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c` (2019 functions, 37 units). The complete original wrapper, archived runner, four comparators, fixed inputs, seed, Torch setup, and all numerical assertions remain auditable.

`verify_migration.py` pins the original wrapper and dependencies by Git blob identity, verifies the complete immutable source archive and its manifest, and proves the entire wrapper's exact byte and AST inverse. Its six explicit edits select the existing complete 2019 build admission, bind this package, and attach the source-inverse record. A source check alone does not qualify native behavior.

`run.py` invokes the unchanged archived runner with the actual build. `qualify.py` executes the unchanged full `qualify_current270` reader and requires the original report to remain unchanged except for its additive wrapper record. It verifies every original numerical row, all 270 native sessions, 284 wire frames, 14 same-process successful-prefix/refusal pairs, complete raw stream bytes, child exits and EOFs, full retained Owner boundary snapshots, and all eleven live Torch provenance checks. This reader does not claim an independent semantic replay of every private allocation transition.

`suite.py` supervises the actual native/live-reference run and full reader. It preserves complete child stdout, stderr, process receipts, failure details, and before/after custody of the independent interpreter, all installed files, and all 12567 fixed wheel members. Every process must complete with its actual exit status, both EOFs, empty stderr, and no forced cleanup. Inputs and actual build artifacts are rechecked after execution.

```sh
python3.12 -I -S -B tests/common2019_base270_v1/suite.py \
  --build-directory /absolute/common2019/native \
  --expected-build-sha256 ACTUAL_BUILD_JSON_SHA256 \
  --reference-prefix /absolute/private-reference \
  --reference-manifest /absolute/private-copy-manifest.json \
  --output /absolute/fresh-original270-output
```

The reference installation must come from the exact official wheel URL in `compatibility/pytorch-oracle-lock.json`, with the genuine pip install report at the lock's declared path. Installing from a local wheel changes `direct_url.json` and is intentionally rejected by the original provenance checks. The private prefix must be prepared by the repository's complete independent-copy builder.

## Qualification state

The source inverse and syntax checks have actually passed. No original270 native execution is claimed by this initial source commit. Runtime qualification requires the complete supervised report and raw artifacts from the exact image. These 270 cases do not close the full original 35-group / 16365-case corpus, all PyTorch operators, or the full HIA rewrite. The existing canonical runtime remains unchanged.
