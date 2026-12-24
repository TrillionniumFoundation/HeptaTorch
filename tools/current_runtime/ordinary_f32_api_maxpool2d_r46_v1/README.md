# MaxPool2d public CPU F32 implementation — R46

This frozen package contains the complete HIA source and Python client for ordinary CPU F32 `functional.max_pool2d` and `nn.MaxPool2d`, including genuine native Long indices and input gradients. The qualified native image is 16,777,216 bytes with SHA-256 `b3d7797c23c9057d68e648063ad024f052115271922e2006e12ebc845b51d67b`. It fits the original image limit exactly; none of the 14 limits was increased.

## Actual qualification of this image

| Fixed population | Result | Lifetime and replay evidence |
| --- | ---: | --- |
| MaxPool2d | 360 / 360 | All 360 eight-table Owner checks and fresh wire/Owner replays passed |
| AvgPool2d | 256 / 256 | All 256 eight-table Owner checks and fresh wire/Owner replays passed |
| Generator/Dropout | 326 / 326 | All 326 eight-table Owner checks and fresh wire/Owner replays passed |
| ELU/CELU/SELU | 410 / 410 | All 410 eight-table Owner checks and fresh wire/Owner replays passed |
| Existing bounded messages regression | 42 / 42 | 42 fresh wire replays, 168 lifetime audits, all public handles revoked |

The total is 1,394 cases, all actually executed on the image above. No score was inherited from an earlier image. The 1,352 cases in the four main groups preserve their original case plans, Torch references, exact comparison rules, Owner evidence and complete native/fresh replay frames.

The MaxPool controls cover the existing finite CPU F32 rank 3–4 population, functional and module calls, values-only and values-plus-indices returns, unbatched and batched inputs, ordinary and view layouts, pooling options, actual gradients, retained/shared graphs, mutation errors, and release behavior. Indices retain their native int64 dtype, shape, storage and version identity. Configuration errors remain part of the original population.

The 326 cases comprise 54 Generator and 272 Dropout observations with their original seed/state/mask/gradient and lifecycle policy. The 410 cases comprise 162 CELU, 162 ELU and 86 SELU observations. They are not a GELU-specific qualification. Other functionality present in the complete source tree is not assigned a new behavior score by this package.

The unchanged 42-case regression is the previously authorized bounded rank 0–2 training DAG population. It includes F64 and retains its original absolute and relative tolerances, 2e-13 and 2e-12, together with exact metadata and raw tensor bits where specified. It is not new F64 coverage, and no stopped high-rank or geometry task was resumed.

MaxPool progressed from 0 / 360 to 348 / 360 and then 360 / 360. All 348 earlier passing rows remain passing. The final 12 differences were exact Saved mutation messages: eight Long-indices messages and four F32 Clone-source messages. The original failed rows, compiler/linker failures, and failed preparation records remain preserved.

## Native implementation and Saved diagnostics

The public calls dispatch to HIA pool operation kind 24. Native code owns option validation, padding, dilation, ceil handling, output values, indices, layout and backward contributions. Python does not compute tensor values or synthesize index arrays.

The values output retains the real input and indices Saved bindings. The Long indices are not represented as a fabricated differentiable parent. Values-only calls preserve the same native lifetime obligations even when the indices object is not returned publicly.

Saved diagnostics validate the live F32 rank 3–4 MaxPool owner, the real cached input/indices source and incarnation, the full typed structure, retained metadata, and Storage/Version bindings. The Long source retains the ordered 13-field header contract and the complete checks after it. The query emits dedicated tag 63276 only for the verified Long indices source; F32 Clone-source diagnostics use the verified source and tag 529. Existing AvgPool and Dropout tags remain unchanged. No reference count, Saved version or retained field is cleared to make an error pass.

The final shape check delegates to the existing `incoming_same_shape` helper using two already validated node IDs. Its complete body and callees are included in the derivation. It compares rank and every shape dimension independently of dtype. The delegation introduces the helper's explicit descriptor/rank reads; the proof claims equivalent validated shape results, not an identical opaque read trace for the entire call.

## Complete source composition and capacity

The program contains 4,372 functions, 64 units, 82 source files, 14 client files and 24,210 external relocations. Relative to the immediate AvgPool parent, 18 old HIA bodies and three client files change, and three functions are added. All original function owners, typed ABI and 14 limits remain intact.

Capacity changes reuse complete ordinary F32 forward and clone implementations and an exactly derived selector representation. Full donor bodies, complete source/client trees and byte inverses are preserved. Independent donor size measurements are historical evidence; only this package's actual 65-process cold build qualifies its final image.

Four complete source/client parent trees are reconstructed:

- The immediate AvgPool parent.
- The F32 ELU/CELU/GELU forward-sharing donor.
- The F32 clone-sharing donor.
- The F32 query-selector donor.

The query-selector donor comes from a separate Conv/Adam branch. Its 11 donor-only functions are explicitly listed as absent from this MaxPool image and restored by the complete inverse. This package does not claim that importing the selector also imports or qualifies that branch's Conv/Adam implementation. Every common function retains its original owner and typed ABI.

## Restore, verify and rebuild

Run these commands from this namespace with Python 3. Every output directory must be fresh. All paths below are relative examples and may be replaced with other new directories.

```sh
python3 restore_source.py --output ./recovered
python3 verify_source.py --package ./recovered --inverse-output ./recovered-parents
python3 verify_qualifications.py --package ./recovered --output ./stored-results
python3 verify_privacy.py --package ./recovered
python3 REBUILD_SOURCE.py --package ./recovered --output ./cold-build
```

`restore_source.py` checks exact namespace membership, every shard and decoded extent, all member hashes and modes, and then restores the content-addressed payload. It does not execute native or Torch code.

`verify_source.py` applies the original source verifier to the full candidate and all four full parents. It checks the original limits, owner maps and typed ABI, reconstructs every complete parent source/client tree, and checks each complete changed, added or donor-only function. The original 82 source and 14 client files are stored unchanged.

`verify_qualifications.py` runs the four unchanged comparators on stored reference/actual observations. For the 42 messages it executes only the original pure comparison function and case loop. It verifies all stored results, native/fresh wire pairs, Owner indices, decompressed Owner bytes and lifetime evidence. It does not rerun native or Torch behavior.

`verify_privacy.py` scans every restored member, nested JSON, declared hex/base64 text, Python literals, HIA attributes and decoded Owner extents. Evidence-only private paths and network identities are projected explicitly. Each public plan has a matching identity rebinding record for the reference and actual top-level `plan_sha256`; all cases, semantics, comparator bytes and policies remain unchanged. Complete original-byte projection inverses remain in the internal handoff.

`REBUILD_SOURCE.py` uses the bundled pinned compiler, linker and original build script to cold-build all 64 objects and the native image in 65 processes. It checks every complete product hash, reconstructs the full link request and verifies all 24,210 relocations. A prebuilt image is not substituted.

`NAMESPACE.json` freezes exact source-package membership. Later large historical archives belong in the separate sibling `tools/current_runtime/ordinary_f32_api_maxpool2d_evidence_r46_v1`; they must not be appended beneath this namespace. This source bundle already includes the complete current five-group observations, raw Owner/wire data, old comparison rows, and 53 complete H request/status/stream records with validated nonces and exit witnesses.

These bounded implementation and qualification results do not assert a complete PyTorch rewrite or transfer qualification to any later image.
