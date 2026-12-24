# Native LayerNorm: independent, reproducible qualification

This package reconstructs the complete LayerNorm source and Python client, builds the native runtime from cold inputs, and executes the original 180-case Torch comparison. The default runtime profile remains **HOLD**.

The qualified native image is 16,142,336 bytes, SHA-256 `a25ac905f15cb33e8aef7f7534e2fe8b5002c65c20023cfdd2d1d8172b9cf8a3`. The independently reconstructed public build produced the same complete native bytes. This qualification belongs to that image and the client in `CONTRACT.json`.

## Public interface

The added interfaces are:

- `nn.LayerNorm(normalized_shape, eps=1e-5, elementwise_affine=True, bias=True, device=None, dtype=None, *, session)`. The session argument is keyword-only.
- `functional.layer_norm(input, normalized_shape, weight=None, bias=None, eps=1e-5)`.

Forward arithmetic, saved values, backward arithmetic, graph ownership, and lifetime transitions execute in HIA. The Python changes provide the normal public API and request marshalling. The frozen cases cover float32 and float64, affine and non-affine configurations, independent bias selection, gradients and no-grad execution, strided input, empty outer dimensions, singleton reductions, constants, epsilon boundaries, invalid parameters, constructor behavior, reset, and Saved errors. Ranks 1 through 4 and normalized suffix ranks 1 and 2 are represented in the fixed controls.

The native request uses command kind 64161, with a private core kind 64163. Public grad-function code 24 names NativeLayerNormBackward0. These are source-level details for integration; callers use the public interfaces.

## Actual qualification

| Group | Actual result on the qualified image |
|---|---:|
| Original LayerNorm comparison | 180 / 180 |
| Complete Owner observations and final cleanup | 180 / 180 |
| Complete fresh-process wire replay | 180 / 180 |
| Original F64 selection, Owner, protocol, and fresh regression | 234 + 16 + 16 + 72 |
| Original broad numerical and protocol groups | 2130 + 14 |
| Original view identity | 16 / 16 |
| Original Copy grad-function group | 36 / 36 |
| Original training | 8 / 8 |
| Original composition | 52 / 52 |
| Original Saved and command-57 rollback group | 204 / 204 |
| Original Saved-message group | 42 / 42 |

The independent public entry also regenerated the full Torch 180-case reference, matched its fixed cases and oracle metadata, and then executed the native comparison, Owner checks, and fresh replays. The source and build prerequisites were actual OS child processes with process IDs, exit status, complete stdout/stderr, and durable log files. Portable process receipts explicitly do not claim to be H runtime authorities. The separately captured H authorities record the enclosing jobs.

The 180-case run compared 31,407 exact fields, 2,522 raw records, and 11,902 numerical values, with 71,468 complete native frames and 1,022 full Owner reads. **There are 241 retained raw-bit difference records. Bitwise numerical equality is not claimed.** Numerical comparisons retain the policy frozen before implementation: float32 atol 1e-5 and rtol 1.3e-6; float64 atol 1e-7 and rtol 1e-7; equal NaNs. Metadata, errors and their messages, layouts, versions, graph identities, ownership, and wire comparisons keep their original exact predicates.

These tolerances are the original standalone LayerNorm contract. This package does not grant a tighter downstream error budget or transfer qualification to a composed successor image.

The Torch environment is 2.15.0+cpu, commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, CPU capability AVX512, one compute thread and one inter-op thread. Original workers, case order, populations, comparison predicates, and CPU settings are retained. The old Saved204 and original F64 groups retain their original command-57 client where required; the qualification metadata identifies those bindings.

## Complete source construction

The reconstructed image contains 4,234 functions, 53 compilation units, 71 source files, and 14 client files. Its ELF contains 22,345 external calls. Cold construction starts 53 compilers and one linker, with no object reuse.

The source change consists of 16 existing whole-function bodies and 39 new functions. Eleven complete donor copies and four complete outlines are recorded. Every original ABI, original owner assignment, and all 14 compiler limits are preserved. Complete reverse construction recovers the 67 parent source files and all 14 parent client files. The copy/outline audit includes every call rebinding; the full Saved outline retains the original body and the explicit LayerNorm additions.

The public reconstruction executes the original generator bytes. Only physical parent paths are rebound through an explicit whole-JSON inverse. The public cold and qualification wrappers retain their complete original programs and full inverse records; the portable adaptation replaces only the prerequisite transport authority with actual local child-process receipts. Source, cold-product, numerical, Owner, lifetime, replay, and case-count predicates remain intact.

## Reproduce the public entry

Obtain the already published parent package `tools/current_runtime/f64_normalization_saved_messages_r46_v1` and reconstruct its source6 candidate and client. Its fixed INPUTS SHA-256 is `22961da4902c5a6ddc9ebaff60e7d3ff57121f40f3a7d1fa69b2f27a66c20358`. The parent native image and exact toolchain bytes are explicit build inputs; they are not downloaded or silently substituted.

Use the entry points from this package with isolated Python:

```sh
python3 -I -B -S reconstruct.py \
  --parent /absolute/parent/generated \
  --output /absolute/work/layernorm-source \
  --source-inputs-sha256 6404234104e672c80ed9f50cf8fccba7b65c583f22c31af0fdb23a191e718de3

python3 -I -B -S build.py \
  --source /absolute/work/layernorm-source/generated \
  --source-report /absolute/work/layernorm-source/REPORT.json \
  --parent-native /absolute/parent/native/heptatorch \
  --compiler /absolute/toolchain/stack-module-compiler \
  --linker /absolute/toolchain/stack-linker-session \
  --output /absolute/work/layernorm-cold \
  --source-inputs-sha256 6404234104e672c80ed9f50cf8fccba7b65c583f22c31af0fdb23a191e718de3

python3 -I -B -S run.py \
  --source /absolute/work/layernorm-source/generated \
  --source-report /absolute/work/layernorm-source/REPORT.json \
  --cold-report /absolute/work/layernorm-cold/REPORT.json \
  --torch-python /absolute/original/oracle/bin/python \
  --output /absolute/work/layernorm-180 \
  --source-inputs-sha256 6404234104e672c80ed9f50cf8fccba7b65c583f22c31af0fdb23a191e718de3
```

Each output directory must be new. The package binds the compiler, linker, oracle executable, every source and client byte, and all complete products before accepting a result. The compiler is 729,088 bytes, SHA-256 b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f; the linker is 450,560 bytes, SHA-256 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68.

## Evidence, restoration, and retained failures

EVIDENCE.json fixes the complete archive, content-addressed manifest, and all canonical base64 chunks. Run:

```sh
python3 -I -B -S restore_evidence.py \
  --evidence-sha256 79679d70fc0ca7b43507aa79ff1442e7bf03ace44e5416b50e20b258ecf07dbe \
  --output /absolute/new/layernorm-evidence
```

The restorer checks every archive member, original byte count, SHA-256, and mode; rejects unsafe or duplicate member names; then independently rereads every restored file. It records the new nine physical fields explicitly. Historical device/inode identities remain historical and are never presented as restored identities.

The archive retains all initial source and binding failures, the first two complete native 180-case runs, their per-field differences, raw numerical records, wire streams, Owner snapshots, and the successful third round. The first native round passed 46/180. The second had 172/180 semantic passes but only 46/180 complete Owner passes; its overall failed status is preserved. The third passed every original condition. Earlier instruction, signature, dependency-cycle, and external-call-census failures also remain unchanged.

Old Saved compatibility paths were physically missing. The full published source6 corpus was restored to a fresh owned directory, original bytes and modes were checked, and only the explicit physical binding was changed with a complete inverse. All failed pre-execution attempts remain in the corpus. The already published 2,244-file source6 corpus is referenced by fixed input and evidence identities instead of being embedded a second time.

The complete original35/default-runtime gate is not granted by this package. Existing source6 Saved24 alias failures remain an unclosed separate baseline; no new Saved24 result is claimed here. No stopped geometry implementation, geometry VM proof, or handcrafted memory witness is resumed. Full rewrite completion and default-profile promotion remain false.
