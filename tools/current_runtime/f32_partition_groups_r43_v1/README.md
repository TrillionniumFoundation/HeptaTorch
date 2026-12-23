# F32 shared partition gradients — R43

This component implements one shared native backward node for tracked F32 split/chunk outputs. Each output remains a Storage/Version alias. Native code validates complete, consecutive partitions, merges disjoint gradient intervals without repeated zero additions, and rejects stale multi-output views. Tensor_split keeps independent narrow semantics.

The complete source is based on [f64_nograd_binary_gradfn_r43_v1](../f64_nograd_binary_gradfn_r43_v1/README.md), commit `9af4d35cc4b2f3821b86f1698e587ae8234ed314`. It adds five HIA helpers and edits nine whole functions while retaining every original function's owner and position. The Python transport changes only construction and ownership of the shared native node; tensor arithmetic and gradients remain native.

## Actual qualification

| Scope | Result |
| --- | --- |
| Original exact partition comparison | **177/177 PASS**, 33,977 native frames |
| Original 30-case protocol test with current opcode | **29 PASS**, final case retained as a public error-class observation failure |
| Same 30 cases with explicit public error observation | **30/30 PASS**, 928 frames |
| Original stale/refresh comparison | **12/14 PASS**, improved from the complete baseline's 4/14 |
| Original public 52-case comparison | **44/52 PASS**, improved from 42/52 |
| Direct and independent portable native builds | **42 compilations + 1 link each; all 42 objects and final image identical** |

The 177-case suite keeps exact gradient bytes and metadata, including signed zero and NaN payloads, rank 1–4 layouts, transposes, offsets, overlap, empty outputs, computed parents, selected outputs, repeated backward, retained gradients and released parent lifetime.

The protocol adaptation retains every original native-status expectation. Public Tensor.backward now raises RuntimeError for stale Saved data and then queries the native gradient-layout warning. The final observer verifies the complete refusal and warning request bytes, exact consecutive frame identities and statuses 6 then 0. It then executes the original gradient-presence and audit assertions. Both earlier failed observer attempts are preserved.

The two remaining stale-suite failures are ordinary narrow/as_strided backward after mutation, both native status 9. The same two failures occur on the unmodified parent image; all eight newly passing cases are multi-output stale checks. Four F64 partition-version cases and four F64/mixed optimizer dispatch cases remain in this component's 52-case comparison. Full PyTorch coverage, original35 qualification and default-runtime promotion remain open.

## Reproduce the complete source and cold build

Use the 60-file candidate emitted by the linked no_grad component as the parent. Supply the exact module compiler and session linker pinned in EXPECTED.json.

```sh
python3 -I -B -S tools/current_runtime/f32_partition_groups_r43_v1/build.py \
  --parent /absolute/path/to/nograd-build/source/candidate \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new/partition-build \
  --inputs-sha256 b5adfcf2cee23652e83e29bf88f8d1daa8c464070f48224cf8c08af7363d0da7
```

Outputs are source/candidate, source/client/heptatorch, native/heptatorch, all native objects and REPORT.json. There are 3974 complete core functions in 42 units. The executable is 15,093,760 bytes, SHA-256 `4890e538974dd4520e112d047eeaaab9d45085c119e207c666ab29f990aea545`. Actual ELF external relocations are 32,474 of 32,768; all 14 resource limits are unchanged. Units scan3920v1_04 and scan3920v1_15 are at 256 signatures, so subsequent composition must respect that actual capacity.

The applier reconstructs and checks every complete changed unit and function, all 60 source files and their exact inverses. It retains all 14 public modules, including prior no_grad, grad_fn, optimizer ownership and partition APIs. The first portable attempt detected a JSON serialization order change in the five appended helper declarations and stopped before compilation; the corrected launcher preserves the original order and reproduces every native byte.

## Reproduce the original tests

The full runners, fixed oracle lock and explicit protocol derivations are in tests/. Use the exact Torch environment from the lock, Python 3.12, and ATEN_CPU_CAPABILITY=avx2. For example:

```sh
ATEN_CPU_CAPABILITY=avx2 /absolute/path/to/oracle/python3 -B \
  tools/current_runtime/f32_partition_groups_r43_v1/tests/tools/current_runtime/view_partition_aggregate_v1/test_partitions.py \
  --binary /absolute/path/to/new/partition-build/native/heptatorch \
  --bindings /absolute/path/to/new/partition-build/source/client \
  --output /absolute/path/to/new/partitions-test
```

Run test_protocol.py and test_stale.py with fresh outputs the same way. The stale runner retains both ordinary failures and returns nonzero.

## Evidence

Complete source/build reports, authoritative process records, original 52-case differences, all test sources and source inverses are included. The lossless archive in evidence/packed contains 49 full artifacts, including every changed function and unit before/after, all complete 177/30/14/52 reports, baseline failures, and portable build results. INDEX.json pins each member, the complete tar and gzip, and every ordered base64 chunk. Raw command/owner archives remain at the pinned operator locations; they are not claimed as embedded in this capsule.

The status 9 ordinary-view defect is being investigated separately. Diagnostic executables are not included or qualified as production runtimes here.
