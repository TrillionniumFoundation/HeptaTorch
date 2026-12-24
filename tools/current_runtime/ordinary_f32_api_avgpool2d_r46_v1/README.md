# AvgPool2d public CPU F32 implementation — R46

This frozen package contains the complete HIA source and Python client for ordinary CPU F32 `functional.avg_pool2d` and `nn.AvgPool2d`. It also preserves the exact Generator/Dropout parent and ten additional source parents as complete, reversible trees. The final native image is 16,777,216 bytes with SHA-256 `a2e76c3ab0f87c4e7f69b04a7c3951a5ef383d047142f2de17f0361de0dbe6bd`. It uses all of the existing image limit; the limit was not increased.

## Actual qualification of this image

| Fixed population | Result | Lifetime and replay evidence |
| --- | ---: | --- |
| AvgPool2d | 256 / 256 | All 256 eight-table Owner checks and fresh wire/Owner replays passed |
| Generator/Dropout | 326 / 326 | All 326 eight-table Owner checks and fresh wire/Owner replays passed |
| Existing bounded messages regression | 42 / 42 | 42 fresh wire replays, 168 lifetime audits, all public handles revoked |

The total is 624 cases. The pool controls use finite F32 inputs, valid ranks 3–4 and fixed configuration errors. They cover functional and module calls, unbatched and batched inputs, contiguous, transpose, narrow and channels-last layouts, empty batches, padding, ceil mode, divisor overrides, actual gradients, retained/shared graphs, mutation messages and release behavior. All pool tensor words, metadata and full Saved mutation messages use the original exact comparator. The Generator/Dropout controls retain their original seeded RNG, state, mask, gradient, configuration and lifecycle policy.

The unchanged 42-case regression is the previously authorized bounded rank 0–2 training DAG population. It includes F64 and retains its original absolute and relative tolerances, 2e-13 and 2e-12, together with exact metadata and raw tensor bits where specified. These 42 cases are not new F64 coverage. No stopped high-rank or geometry task was resumed.

All three groups were executed against the image above. No result was inherited from a parent image. Pool progress was 0, 180, 232, 252 and finally 256 passes, with every earlier passing row preserved. Source, parser and link failures, a cancelled preparation, the first 326-case outer timeout and the formally retired unobserved launch remain in the evidence. The retired launch's historical effects remain unknown. The complete 326-case retry used the unchanged capture controller and its existing 900-second worker deadline; only the shorter outer deadline and output directory were corrected.

## What changed

The public calls dispatch to the existing HIA pool operation, kind 23. The implementation adds exact pool option and extent handling, preserves the actual forward output layout, and uses that layout when constructing native gradient contributions. It does not synthesize Python tensor arithmetic or patch observed gradient versions.

Saved error diagnostics retain the real Pool Saved cache and its source incarnation. A dedicated metadata validator recognizes an already retained owned view only after the exact reference-count and Saved binding checks. It preserves the cached and current source checks, full typed structure, live state and version mismatch semantics. Generic metadata validation remains unchanged.

Capacity changes preserve the original function ABI, existing owners and all 14 limits. The package includes complete coefficient/index derivations and full before/after bodies. Four functions additionally remove unused internal block parameters; their function ABI and all non-control operations remain unchanged. A future combined change touching these functions must recompute that projection from the combined body.

The current program has 4,369 functions, 64 units, 82 source files, 14 client files and 24,188 external relocations. Relative to the direct Generator/Dropout parent, 19 old functions and three client files change, and three functions are added. Eleven full parent source/client trees are included. Two failed intermediate parents contain one discarded helper; the inverse format explicitly restores it rather than claiming it is present in production.

## Restore, verify and rebuild

Run these commands from this namespace with Python 3. Each output directory must be fresh. Paths below are examples and can be replaced with any new directories.

```sh
python3 restore_source.py --output ./recovered
python3 verify_source.py --package ./recovered --inverse-output ./recovered-parents
python3 verify_qualifications.py --package ./recovered --output ./stored-results
python3 verify_privacy.py --package ./recovered
python3 REBUILD_SOURCE.py --package ./recovered --output ./cold-build
```

`restore_source.py` checks exact namespace membership, every shard and decoded extent, all file hashes and modes, then restores the content-addressed payload. It does not run native or Torch code.

`verify_source.py` applies the original source verifier to every complete source tree, checks the original 14 limits, typed ABI and owner maps, and reconstructs all eleven complete parents byte for byte. The original 82 source and 14 client files are stored unchanged.

`verify_qualifications.py` runs the unchanged pool and Dropout comparators on their stored observations. It executes only the original pure comparison function and case loop from the existing messages runner for the stored 42 observations. It verifies all stored case results, native/fresh wire pairs, Owner indices, decompressed Owner bytes and lifetime evidence. It does not rerun native or Torch behavior.

`verify_privacy.py` scans every restored member, nested JSON, declared hex/base64 text, Python literals, HIA attributes and decoded Owner extents. Private paths and network identities are projected in evidence only. The pool/Dropout public plans have explicit identity rebinding records for the reference and actual top-level `plan_sha256`; all cases, semantics, comparator bytes and policies remain unchanged. Complete original-byte projection inverses are retained in the internal production handoff.

`REBUILD_SOURCE.py` uses the bundled pinned compiler, linker and original build script. It cold-builds all 64 objects and the native image in 65 processes, checks each product's complete bytes and SHA-256, reconstructs the full link request and verifies all 24,188 relocations. No prebuilt native image is substituted.

The exact source namespace is frozen by `NAMESPACE.json`. Large historical evidence belongs in the separate sibling namespace `tools/current_runtime/ordinary_f32_api_avgpool2d_evidence_r46_v1`, and must not be appended under this source namespace. The current source bundle already includes the complete current three-group observations, raw Owner/wire data, old comparison rows and 53 full H request/status/stream records.

These are bounded implementation and qualification results. They do not assert a complete PyTorch rewrite or transfer qualification to any later image.
