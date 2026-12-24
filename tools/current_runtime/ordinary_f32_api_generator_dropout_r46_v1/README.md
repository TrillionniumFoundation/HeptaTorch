# Ordinary F32 Generator and Dropout — r46

This package contains a complete frozen HIA source and Python client snapshot, the bundled compiler and linker, three complete parent inverses, and the original 326-case observation evidence. The candidate passed 326/326 cases, including 326 eight-table Owner audits and 326 fresh wire/Owner replays, on the same native executable.

The qualified executable is **16,777,216 bytes**, SHA-256 **0574231ffe127e3457754194e557ee8ec1f0350824ade6818d0bb40c55bc5e4d**. The source has 4,366 functions in 64 units, 82 source files, 14 client files and 24,160 external calls. A complete cold build runs 64 compiler processes and one linker process. All original 14 limits remain in force; this image has **zero remaining image bytes** under the existing 16 MiB limit.

## Qualified behavior

The fixed controls contain 54 Generator/state cases and 272 Dropout cases. They cover ordinary finite F32 tensors with ranks 0–4, actual input and companion gradients, retained and final backward calls, Saved mutation failures, in-place tensors and views, probability endpoints, evaluation mode, empty tensors, construction errors, and object cleanup.

Generator operations use actual native RNG handles. State is a genuine uint8 Tensor with the complete CPU state bytes. Qualified public operations include manual_seed, initial_seed, get_state, set_state, clone_state and the corresponding tested default-generator functions. No Python tensor arithmetic or random-number fallback implements these operations. Nondeterministic seed(), other random-distribution APIs, other Dropout variants, CUDA, F64 tensor behavior and higher ranks are outside this qualification.

The comparison policy is the original one. All serialized semantic observations are exact. Saved and state errors compare their complete messages; other construction/API errors compare exception classes while retaining full diagnostic messages and tracebacks. The application-error protocol retains the original error code and cause: after a qualified leaf/view rejection, RNG consumption is preserved, the input is unchanged, temporary noise is released through the normal cleanup path, and the caller still receives a failure.

## Restore and verify

Run from a checkout of this repository, choosing fresh output directories:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_api_generator_dropout_r46_v1/restore_source.py --output restored-generator-dropout
python3 -I -B -S tools/current_runtime/ordinary_f32_api_generator_dropout_r46_v1/verify_source.py --package restored-generator-dropout --inverse-output restored-generator-dropout-parents
python3 -I -B -S tools/current_runtime/ordinary_f32_api_generator_dropout_r46_v1/REBUILD_SOURCE.py --package restored-generator-dropout --output rebuilt-generator-dropout
python3 -I -B -S tools/current_runtime/ordinary_f32_api_generator_dropout_r46_v1/verify_qualifications.py --package restored-generator-dropout --output checked-generator-dropout
python3 -I -B -S tools/current_runtime/ordinary_f32_api_generator_dropout_r46_v1/verify_privacy.py --package restored-generator-dropout
```

Restoration checks exact namespace membership, each shard, compressed and decoded extents, content-addressed members and modes. Source verification reconstructs all 82 source files and 14 client files of each parent, checks every old function owner and typed ABI, and applies the original build gate including its module dependency and capacity checks.

The three parents are common 4b2f, capacity d9ff, and immediate source13. Source13 is a source-only parent whose original link failed; its inverse is preserved without implying a successful native qualification. Relative to d9ff, this candidate changes ten existing function bodies, adds five functions in existing units and changes four client files. Relative to common 4b2f it also includes the separately identified capacity changes. Complete before/after function bodies and client diffs are visible under `changes/`; complete source and client trees are restored from the bundle.

The cold-build command uses only the bundled pinned toolchain and full frozen source, with no reused object files. It verifies all 65 resulting ELF artifacts against their original byte lengths and SHA-256 values, reconstructs the complete link request, and checks the exact executable. It does not execute the native application.

Stored qualification verification invokes the original comparator and checks every original comparison row. It also verifies all **9,483 current actual files**, all **111,652 request/response frame pairs**, all fresh replay bytes, every Owner index and census, and the complete bounded decompression and hash of every distinct Owner extent. It does not run Torch or rerun native behavior. The frozen worker and comparer remain available under the restored `controls/dropout326/` directory.

## Observation provenance and failed candidates

The Oracle factory originally used clone followed by reshape, which retained a hidden base. The approved observer correction adds detach before requires_grad_ so that both factories create the same independent leaf. Full factory observations showed unchanged raw values, shape, stride, offset, dtype, version and leaf status. The original plan and comparer were retained; all 326 reference, baseline and candidate observations were rerun with the corrected worker. Old references, the whole worker inverse and the original failure records remain available through the included evidence and internal production handoff. No gradient was cleared to change a result.

The package retains the original 304/326 stage and its 22 failures, earlier comparisons, original source preflight failures, rejected links and 68 complete recorded job status/stdout/stderr sets. The final 326/326 result preserves every earlier passing case. Larger historical raw evidence belongs to the separate sibling namespace `ordinary_f32_api_generator_dropout_evidence_r46_v1`; its creation does not change this frozen source namespace.

Private execution paths are explicitly projected to portable identities. Source, client, worker, comparer, numerical case semantics and wire bytes stay unchanged. The public PLAN retains every case and the original comparison policy; only its identity paths are projected. Projected reference and actual reports bind their top-level plan_sha256 to that public PLAN, with an explicit reversible identity record. Complete private forward/reverse records are retained internally. Nested JSON strings, declared text encodings and decoded Owner extents are included in privacy verification.

This is a bounded public-API qualification. It does not establish a complete PyTorch rewrite and does not transfer scores from other native images.
