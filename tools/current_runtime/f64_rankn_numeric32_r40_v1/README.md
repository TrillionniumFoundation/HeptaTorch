# F64 rank-N numeric32: complete native gradient increment

The original fixed 32-case as_strided matrix now passes all 32 semantic comparisons and all 32 lifetime checks. The 12 previously failing tracked F64 cases are closed in this finite population. The original eight no-grad two-view release-order cases still pass. Their observers, plans, reference values, and execution controllers are unchanged.

This package restores the already published capacity source and applies 24 complete function replacements plus nine native helpers. The standalone paired Python client has 13 modules. Its only change from the capacity client routes tracked F64 high-rank as_strided through opcode60025, preserving the existing tracked F32 and no-grad behavior.

## What changed

Seven structural functions admit and validate F64 geometry, seed dtype, shape equality, metadata refresh, and lifecycle audits. Seventeen numerical functions use the correct element width for gradient storage, allocation, fill, copy, gather/scatter, accumulation, reduction, and overlap division. Nine helpers include six exact renames or raw-mode specializations of established F64 kernels. The original source controller verifies every whole-function predecessor, the complete aggregate inverse, helper derivations, ownership, import dependencies, and unchanged compiler limits.

There are 3,950 aggregate functions and 42 compilation units. Both the source census and the qualified native image have 32,751 external calls, leaving 17 under the unchanged 32,768 bound. All 14 compiler limits remain fixed.

This is a bounded opt-in increment. It does not promote the default runtime, close the original35/source33 gates, or claim full PyTorch equivalence. Complex high-rank integration has its own paired-client and native qualification.

## Reproduce source, cold compilation, and real tensor cases

Run from the repository root with a new absolute output path and the pinned Linux x86-64 compiler and linker:

```sh
python3 -I -S -B tools/current_runtime/f64_rankn_numeric32_r40_v1/run.py \
  --repository "$PWD" \
  --output /absolute/new/f64-numeric32-reproduction \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --inputs-sha256 d9c0be027d65bb37f88ba0520619164ed8d66acc9dddebd399cddeaa2504b435
```

The public entry restores the published capacity source through its existing entry, reconstructs all 60 source/client/helper files, and reruns the original numeric source controller. Only paths for its pinned dependencies and output are rebound. It cold-compiles all 42 objects and links the exact qualified image with no object reuse.

It then restores every archived evidence member and executes the unchanged original32 and multiview8 controllers on the newly built image. These run 80 native/replay sessions. The checker compares all observed32 fields to the frozen actual Torch reference, verifies lifecycle/revoked-reference contracts, and compares the complete request and response streams. All 160 archived-versus-fresh stream pairs must be byte-identical. No failed case or field is dropped.

The actual Torch reference is reused, not executed by this entry. Its complete 228,280-byte result file, original capture reports, fixture sources, and installed-file identity records are in the evidence archive. The final AI395 native32 case-result file is byte-identical to that reference.

For source-only reconstruction, run restore.py with --repository, --output, and the same --inputs-sha256. It creates a sibling .work directory containing the complete source-reconstruction process history and refuses existing outputs.

## Preserved failed work

The evidence carrier includes the complete original baseline32/8, construction3 and structural6 intermediate native32/8 runs, all complete request/response streams, source patches and seed gate, all numeric-v1 through numeric-v4 files, and the final independent qualification. The v1/v2 controllers terminated successfully with SOURCE_DRAFT reports; they did not pass source qualification or execute a cold build. The v3/v4 placement searches failed their call-capacity assertions. Their complete stdout/stderr and authoritative process states are preserved.

The final complete source, 42 objects, image, and tools are recreated and checked by the public entry. Duplicate cold products are recorded with exact byte counts, SHA256, and nine physical fields instead of being copied into the evidence carrier. All semantic observations, failure records, and wire streams are retained in full.

## Fixed products

| Product | Bytes | SHA256 |
|---|---:|---|
| Runtime | 13053607 | 1d2781eef462604767892a257727818b3efad738ddb898a8cc6c2b5ca260416c |
| Manifest | 7989 | c78a38ccd2382ac65703bc1b8edaaaac21e91773e26b5f3062096b0d2732a45b |
| Native image | 14970880 | e214faf76ef73ed6206f9d35aef1e9cb8d316cee77857f58674e9ae48c67b68b |
| Paired client index | 1649 | 2d505aa0db23bb053b4617d83bd04068424a82959087c13795f41fe3107f8a33 |
| Compiler | 729088 | b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f |
| Linker | 450560 | 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68 |

The sole published source dependency is tools/current_runtime/f64_numeric_capacity_r40_v1 and its already published transitive union/audit source resources. Reconstruction does not depend on an unpublished AI395 or ROG working tree.

## Verified public-entry execution

The complete public command executed successfully on AI395. It restored all60 files, started42 compiler processes and one linker with no cached objects, reproduced every pinned object and the identical image, and executed the original32 and8 controllers. All32 semantic and32 lifetime checks and all8 multiview cases passed. All160 archived-versus-fresh complete request/response stream pairs were byte-identical. The process exited zero with complete durable stdout/stderr and authoritative terminal state. QUALIFICATION.json and qualification/ preserve the exact invocation, process receipt, full public/source/build/case reports and comparison. ROG reproduction is additional ongoing validation, not a prerequisite for this completed result.
