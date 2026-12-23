# Cumulative HIA runtime with tracked leaf gradient seeds

The public entry integrates F64 tracked views, self-multiplication, complex construction/alias/fill, the capacity layout and tracked leaf gradient seeds into one native HIA image. The actual complete Make execution passes **all 26 supervised phases** after a fresh build of every compilation unit.

## Build and use

Run from the repository root with Python 3.12:

```sh
make native-tracked-seed-reproduce
python3 build/rankn-tracked-seed-r41/python.py build/rankn-tracked-seed-r41/example.py
```

The output directory must be absent. Select an interpreter and a fresh output explicitly when needed:

```sh
make native-tracked-seed-reproduce \
  HT_TRACKED_SEED_PYTHON=/absolute/path/to/python3.12 \
  HT_TRACKED_SEED_OUTPUT="$PWD/build/tracked-seed-next"
```

The entry restores the exact compiler and linker from repository inputs. To use an existing pair, set both `HT_TRACKED_SEED_COMPILER` and `HT_TRACKED_SEED_LINKER` to absolute paths. `HT_TRACKED_SEED_TIMEOUT` sets each phase's maximum duration. The default supervision path is the original native owned-process supervisor.

The generated `python.py` launcher checks the complete paired client and native image before starting a user script. The paired frontend has thirteen modules and preserves the complete existing Tensor implementation.

## Verified complete execution

[QUALIFICATION.json](QUALIFICATION.json), the [full entry report](evidence/complete-entry.json) and the [actual Make process receipt](evidence/complete-entry-make.json) bind the run. Make exits 0; the entry completes in 179.082 seconds. All 2,181 accepted inputs retain their bytes and nine recorded physical identity fields.

| Same native image | Passed |
| --- | ---: |
| Original F64 tracked views | 32 / 32 |
| Original multiview cases | 8 / 8 |
| Independent F64 regressions | 16 / 16 |
| Frozen-reference stride-sensitive reductions | 6 / 6 |
| Original external-seed controls | 6 / 6 |
| Self-multiplication and saved-version controls | 16 / 16 |
| Original tracked leaf seed cases | 6 / 6 |
| Complex construction, alias and fill populations | 184 / 184 |
| Original historical numerical cases | 2,130 / 2,130 |
| Original protocol controls | 14 / 14 |
| Paired public-client example | 1 / 1 |
| Launcher controls | 6 / 6 |

Each original population keeps its observers, fixed numerical policy, native lifetime predicates and saved-wire replay requirements. The tracked leaf seed population previously passed 2/6 and failed 4/6 on v19; both the [original baseline](evidence/tracked-seed6-v19-baseline.json) and [successful candidate](evidence/tracked-seed6-v21.json) are retained. Runtime reproduction uses the frozen actual Torch observations.

The launcher controls contain four real native sessions and two single-byte startup refusals. [LAUNCHER_BINDING.json](LAUNCHER_BINDING.json) preserves all eight original support/control functions and every original case body. [ENTRY_BINDING.json](ENTRY_BINDING.json) reconstructs the complete v19 entry source from the explicit pipeline changes; the published v18 process engine remains byte-identical.

## Source and capacity changes

The source chain restores v18, applies the six-function v19 complex integration, moves complete functions into the v20 capacity layout, then applies the v21 tracked-leaf admission change. Every one of the three increments executes its full 46-file inverse. The frontend also executes its complete thirteen-module inverse.

The capacity change preserves all 3,964 complete function bodies and the aggregate runtime while releasing 696 external-call slots. The tracked leaf change modifies three conditions in `r41_rankn_external_seed_valid`, admitting a valid leaf seed with either value of `requires_grad`. All descriptor, dtype, shape, layout, public-reference, Version, zero-operation and zero-parent-graph requirements remain enforced. This adds three instructions and no calls; the other 3,963 complete bodies remain unchanged.

| Product | Bytes | SHA256 |
| --- | ---: | --- |
| Complete HIA runtime | 13,104,363 | `d74a132cf765ece24a26d8c38997ebd29210e2b19d43d4cd9a96ef5c66bafd51` |
| Source manifest | 7,986 | `90967427942c6dd20b6b54e8a077883b61467b9f24d0bf7c3dcbee9427068bdf` |
| Native image | 15,028,224 | `37354bc1e987780547c92b1375e9992e3415e3c4875da399c507b8ca5ae54f6a` |
| Complete client index | 1,649 | `749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813` |

The image uses **32,068 of 32,768 external calls**, leaving **700**. The original fourteen compiler/linker limits remain unchanged. All 42 objects are newly compiled and the linker runs once; no previous object is reused. The existing actual-stride reduction order, retained-gradient ownership, two-edge self-multiplication and SavedVariable version checks remain in the same runtime.

## Frozen resources and evidence

`SEED6_SOURCE_INPUTS.json` binds nine original files under `frozen-v7/`, including the complete original six-case controller, shared observer, plan and Torch reference. `qualify_seed.py` restores these bytes directly from the package and records the complete input inventory. `qualify_complex.py` changes only the explicit native product binding of the previously frozen qualifier; [COMPLEX_BINDING.json](COMPLEX_BINDING.json) preserves its full inverse.

The [independent cold/F64/historical archive](evidence/native-f64-legacy-v21.tar.xz) preserves 15,696 original files and was read back against every original byte. Its [receipt](evidence/native-f64-legacy-v21-receipt.json) and internal excluded-product index identify 218 rebuildable image/object/source copies separately. Complete new Make outputs remain retained on the execution host for separate archive publication.

The [CI workflow](../../../.github/workflows/hia-rankn-tracked-seed-r41.yml) runs the same complete target and saves its output while preserving executable modes. The remote CI result is recorded separately when the workflow runs.

The original [source/cold/six-case checkpoint](CHECKPOINT.json) is retained as execution history. The [full PyTorch acceptance ledger](../../../compatibility/full-acceptance.json) keeps all seventeen original subsystem requirements and status HOLD; this entry qualifies the explicit CPU image and populations above.
