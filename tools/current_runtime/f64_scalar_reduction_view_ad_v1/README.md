# Bounded F64 scalar reduction views

This connects tracked F64 sum/mean results to typed views and the existing unary reverse traversal. Immediate graph parents remain distinct from the ultimate storage/view root.

## Exact implementation

Parent source: `6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1`.
Candidate: `fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141`.
New 13,836,288-byte native image: `4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef`.

Eleven complete old/new function pairs and four added helpers have full source/unit inverses. The projection has 3,752 functions. All 31 units retain the fourteen original limits; external calls are 32,482 of 32,768. Changed units: 03/04/05/08/11/18.

* Scalar validation preserves geometry, binding, version, parent order and unused fields. A complete root-view census replaces only the former zero-held-view condition.
* Typed shape-view construction captures complete scalar-parent admission before allocation, records kind 44, then validates the result.
* A single-element parent view retains its immediate graph edge and the same ultimate scalar root. Full decreasing-budget parent checks remain. The unique parent destination makes the existing physical-address VJP valid.
* The generic chain checker and linear VJP recognize kinds 7/8. Mean division occurs in a separate broadcast gradient; retained output gradients keep the original seed.
* Public release/collection extend existing exact clone/root hold accounting to reductions. Existing private-parent and zero-reference branches remain.

This increment uses inline rank at most four and bounded 256-element parent/view traversals. A newly admitted nested shape-view parent has exactly one logical element and a scalar sum/mean root. Arbitrary overlapping-parent composition is outside this increment. Helpers retain their caller/owner assumptions; no arbitrary-memory theorem is claimed.

## Actual results and custody boundary

Distinct H job `1a294d30ba0-d253-773` succeeded with complete durable streams, 1,030 stdout bytes and zero stderr. Generation, unchanged check-only, and fresh cold build passed. All 32 compiler/linker processes exited zero without reused objects. Unmodified matrices passed mean41, previous168, and new6.

Root separately reported canonical74+18 passing with 1,418 actual Torch comparisons; the independent peer reported its unchanged eight cases passing. Their separate publications preserve physical execution identities. This task's own expectations are analytical; it did not execute Torch.

The prior d200 image failed the six new cases: shape views lacked graph edges and generic reverse traversal lacked scalar dispatch. Another attempt stopped at unit18 compiler exit2 because of duplicate block parameters. The final generator performs exact block alpha-renaming. Historical failures remain.

This small package contains the implementation/inverses, frozen drivers, complete local source admission, full 32-tool build receipt, authoritative process streams, and the original six-case baseline. Baseline binary frames are losslessly encoded as base64; decoded identities are in `binary-originals.json`.

All physical native products, all 215 per-case originals, and complete H failure histories remain in the separately sealing custody archive. They are explicitly NOT claimed transferred by this small package. Source33, original35, default and full-PyTorch qualifications remain false. ENOSPC while creating the first README is preserved as an empty failed artifact; publishing did not repeat native execution.

## Reproduction

Run `python verify.py` to check every public byte, decode baseline frames, and validate complete receipt consistency. `--basis-source /path/to/6c5e/runtime.hepta` additionally reconstructs the complete source and reverses it byte for byte.

With the frozen parent source, its 92110493 build receipt, unchanged 7cf05655 builder and original compiler/linker:

```sh
python source/generate.py --source BASIS/runtime.hepta --output NEW_DELTA
python source/materialize.py --basis-source BASIS --basis-build BASIS_BUILD --builder BUILD_PY --delta NEW_DELTA --output NEW_SOURCE
python BUILD_PY --manifest NEW_SOURCE/manifest.json --source-root NEW_SOURCE --check-only --output NEW_CHECK
python BUILD_PY --manifest NEW_SOURCE/manifest.json --source-root NEW_SOURCE --compiler COMPILER --linker LINKER --output NEW_COLD
```

The included drivers accept the new image, full SHA256, frozen bindings and fresh output directories. Exact arguments and input identities are in the execution request/build receipt. All 41, 168 and six-case assertions remain unchanged.
