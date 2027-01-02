# F32 mean first-gradient version: isolated HIA source repair

This delivery changes one complete HIA function, `expm1_previous_incoming_describe`, in `scan3920v1_02.hepta`. It adds three total scalar operations to classify graph kind 63324 as an owned computed contribution. The numerical mean/backward algorithms and every other complete function remain unchanged.

## Original observed failure

The original layout run 78977 completed all 12 cases and 36 stages. Case 31, `old-f32-mean-33`, had one difference: after implicit backward, `base_gradient.version` was 1 instead of the fixed Torch reference's 0. All other fields, complete storage bytes, logical values, shape, stride, dtype, output values and gradient values matched. Its native process finished normally; this was a semantic failure, not an incomplete transport.

The independent read-only audit 67214 re-read the complete original PLAN/reference/native reports and the six recovered case31 files. It checked all 98 original request/response/JSONL frames, their exact byte hashes and EOF, the mean request at frame 29, backward at frame 63, and public53 at frames 26, 58 and 98. It did not replay any request, start HIA/native, or run Torch. The full original case and all six raw streams are retained in lossless JSON carriers. The old failure remains a failure.

The original full report pins are:

- Reference: Git `7fe5ca943f5d5833c821871f87db03db17af9dd6`, 126,907 bytes, SHA256 `a05bff930e5ee12f56d183086db9e0f3cdf34e447d9626c4bd75c172bcc69caa`.
- Native: Git `2f316251be4d3d9ff9b202407b25124de5e97b0e`, 819,393 bytes, SHA256 `b0516fd55d9c928f9f6a2d21058eeecec986d2e61aae30622082d17fc8131982`.

## Source finding and exact change

The mean provider tags its result with kind 63324. Its existing backward path validates the complete F32 metadata, computes a new scaled gradient and sends it through the normal incoming-contribution machinery. The old contribution classifier omitted that tag from its owned-contribution branch, falling through to the code that overwrites the contribution kind with 1. The existing first-gradient accumulator's direct-adoption path requires the owned contribution kind and its other unchanged ownership/layout conditions; the old copy path increments the newly exposed gradient's version.

The patch changes the final branch predicate from `sign_frac_owned` to `sign_frac_owned OR (kind == 63324)`. It adds no calls, loads, stores, blocks, imports, exports or functions. All old true decisions remain true and every other kind retains its old decision. The old call order, ownership predicates, adoption checks, existing-gradient accumulation, version updates and numerical bodies remain byte-for-byte unchanged. Complete before/after functions, complete before/after unit02, direct callers and relevant full numerical/ownership bodies are included.

This is a source-level diagnosis and candidate repair. It is not a claim that arbitrary Owner states, all shapes or all first-trap behavior have been dynamically proved.

## Actual source validation

New execution 91166 passed the original 10 CPU-second / 15 worker-second / 20 outer-second / 256 MiB source bounds. Observed child CPU was 3.798091 seconds, wall time 3.922418036 seconds and max RSS 166,540 KiB. Exit was 0, both real pipes reached EOF, stderr was empty and the process group was absent.

The checker loaded all 113 original inputs under their fixed ENTRY, applied the complete function substitution in memory, ran the original complete 64-unit source-envelope/ABI/import/export/DAG checker, and re-read all original physical inputs. Candidate counts are 4,668 functions, 45,290 blocks and 215,009 instructions. Imported call instructions remain 27,456. All 4,667 other complete function bodies and 63 other complete units are unchanged. All 14 original caps are unchanged.

The candidate runtime is 16,212,490 bytes / SHA256 `9bbb4f4f7bae5eb9df4cbd8174a1f4554e774fdb10fc72802901ca5d77c72a35`. Candidate unit02 is 496,604 bytes / SHA256 `5b17ff0c806f3f21c5f78ebaa85a8622e6ad631073870776a8a08210b5611ca2`.

This check is an in-memory complete source candidate, not a newly materialized 113-file ENTRY qualification. Native compiler semantic validation and the fixed public case31 regression have not been run on this candidate. Root will combine this exact body patch with ConstantLR and the independent broadcast-sum patch, materialize a new complete113, and perform one new build and application validation.

## Exact source recovery

The temporary filesystem reset after earlier work. Recovery 23351 re-read all 18 immutable Git parts of the complete b7 composition carrier and independently validated all 162 members, CRC, SHA256, Git blob identity, DEFLATE EOF and full output readback. The old physical identity was not inherited. Recovery 45030 used the original complete ConstantLR relation to reverse only its three function changes, complete math unit, manifest, PROFILE and ENTRY. It recovered every one of the 113 exact D5 source files before this patch.

The b7 carrier is identified by ledger `742f516ee1c9ca857c29fdf42dfa2756efdc5f89`, INDEX `a859d0d7a87a31cc1a6727e474421d93af9a207d`, and ZIP SHA256 `d721a0e98d441d41abaa959540a4d16c528455e5b361fcb05a7a4a24d21671ab`. The fresh `B7_NEW_PHYSICAL_MANIFEST.json` records all 113 new entities and the ENTRY with decimal-string physical fields. It does not rewrite any historical observation.

## Reconstruction and limits

`PATCH.json` contains the complete before/after body and exact single textual edit. The parent runtime and full unit are pinned. `COMPLETE_SOURCE_RELATION.zlib.json` carries the complete source relation, full old/new unit and all64 source pins; its decoded and compressed hashes are explicit. `RECOVER_FIXED_D5.v1.py` reconstructs exact D5 from the independently restored b7 carrier. `PREPARE_MEAN_OWNED_GRADIENT.v1.py` reproduces the source-only patch/check at the recorded paths.

No native compiler, linker, source VM, new Torch reference, damaged Owner test or malformed wire test was executed by this delivery. No main/ref, registry, production default, resource cap or original record was modified. Source-only success does not confer application, numerical, cgroup, whole Owner, full SOURCE or complete PyTorch qualification.
