# HIA self-multiply layout, strided seed and gradient versions

This increment completes the six self-multiply cases in the frozen 16-case layout population. Rank-5 and rank-64 tensors preserve the actual PyTorch output layout and match two successive backward observations with contiguous and permuted gradient seeds. The same source includes the independently published retained-root descriptor repair.

## Implementation

Six complete existing HIA functions change against qualified V25r2. No function is added. The other 3,959 complete bodies, all original signatures, 42 module owners, module dependency graph and 14 compiler/linker limits are preserved.

| Function | Change |
| --- | --- |
| `r41_selfmul_forward` | Derive output layout with the existing rank-N F64 binary layout routine before writing values. |
| `r41_selfmul_fill` | Store each logical result through the checked layout-aware F64 store. |
| `r41_selfmul_valid` | Accept valid non-overlapping dense output layouts while retaining complete ownership, generation, binding and SavedVariable checks. |
| `r41_selfmul_backward` | Admit the fully validated external strided seed path and advance the common contribution version before leaf/view propagation. |
| `r41_selfmul_capture` | Validate and capture that external strided seed under the existing retained-gradient ownership contract. |
| `to_strided_view` | Preserve the root identifier established by the guarded constructor. |

The contribution version belongs to the common self-multiply result. Advancing it only on a direct-leaf branch fixed contiguous leaf cases but left identity-view propagation inconsistent. The final change advances it before branch selection. Existing view scatter and layout-copy paths then determine whether the accumulated leaf gradient retains that version or acquires fresh storage. The frozen reference observes this distinction directly.

## Exact products

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| V25r2 basis runtime | 13,117,584 | `243b65c551def304e8de563097a2d5dea13277b2bca1b0dcad0b8a878cd76d41` |
| V26r4 runtime | 13,118,640 | `3e894e6ec6ddafe4cd5892ba0d4047309c282b240331d362c26a9b94f7d58c26` |
| V26r4 manifest | 7,984 | `2f764f395bde99f04db2f97696a13bf832ce14b63329c7653c195d6e49589a0a` |
| V26r4 cold native image | 15,040,512 | `5aabb9f0d8e0de8f52a8182ccd7f6be27bb8f978110583082e75f3c7bf697a74` |

The image has 3,965 functions and 32,086 external call sites, leaving 682 slots under the unchanged limit. Complete forward and reverse application reproduce all 46 source/tool files. A fresh build runs 42 compiler processes and one linker process without reusing objects.

## Frozen observations and preserved failures

The layout population contains six self-multiply cases and ten independent-input or shared-leaf alias cases. Every run uses the same complete frozen actual-Torch reference. Values, shape, stride, storage bytes, identity relationships, version counters, retained gradients and previously held gradient wrappers are compared without normalization.

| Image | Layout passes | Lifetime / raw replay | Remaining observation |
| --- | ---: | --- | --- |
| V25r2 | 0/16 | 16/16 each | Output layout, non-contiguous seed and gradient differences; distinct input refusal. |
| V26r1 | 0/16 | 16/16 each | Output layout improved; strided seed and contribution versions incomplete. |
| V26r2 | 4/16 | 16/16 each | Two contiguous self cases have incorrect gradient versions; ten distinct input refusals. |
| V26r3 | 6/16 | 16/16 each | Ten distinct input refusals. The separate exact historical identity-view seed transition exposes the common version issue. |
| V26r4 | 6/16 | 16/16 each | Ten distinct input or alias cases return status 7 before forward completion. |

V26r4 passes the unchanged error-gradient population: 16 cases, 32 error events, all 16 lifetime checks and all 16 raw replays. The historical regression passes 2,130 numerical cases and 14 protocol controls. Its independent postcheck validates 194,354 raw frames and unchanged accepted inputs.

The historical self-multiply and leaf-self-multiply populations each retain **14 passes and 2 preserved failures**. Those failures expect particular strided seeds to be refused; the new runtime accepts them. Original drivers and results remain unchanged. Separate positive transition populations preserve those exact setup/seed requests and compare successful behavior against independently captured PyTorch observations. Both positive populations pass **2/2**, with zero semantic differences and complete lifetime/raw replay checks. The view transition covers parent-handle revocation, two backward rounds, held/current gradients, and the freed-graph error's retained-gradient side effect. The leaf transition observes the retained gradient version advancing from 1 to 2 on the same leaf-gradient object and storage.

The ten distinct-input cases are addressed by subsequent paired-multiply work. Default-promotion/source gates and the full PyTorch rewrite remain open. This increment does not inherit V25r2's complete 39-phase qualification: complex184, tracked-leaf6, tracked-view6, computed6 and the complete paired-client/launcher entry have not been rerun on this image. The qualification record lists only actually executed populations.

## Reproduce source and native construction

Use the [V25r2 public entry](../rankn_error_grad_r41_v2/PUBLIC_ENTRY.md) to restore the complete basis. After its default invocation, the basis is `build/rankn-error-grad-r41-v2/source` and the paired client is `build/rankn-error-grad-r41-v2/client`. Set variables below to absolute paths and use absent, disjoint output directories.

```bash
python3.12 -I -S -B tools/current_runtime/rankn_mul_layout_r41_v4/apply.py \
  --basis "$HT_V25_BASIS" --output "$HT_V26_SOURCE"

python3.12 -I -S -B tools/current_runtime/rankn_mul_layout_r41_v4/apply.py \
  --basis "$HT_V26_SOURCE" --output "$HT_V26_RESTORED" --reverse

python3.12 -I -S -B "$HT_V26_SOURCE/tools/current_runtime/build.py" \
  --manifest "$HT_V26_SOURCE/tools/current_runtime/source/manifest.json" \
  --source-root "$HT_V26_SOURCE/tools/current_runtime/source" \
  --compiler "$HT_REPO/build/pinned-tools/stack-module-compiler" \
  --linker "$HT_REPO/build/pinned-tools/stack-linker-session" \
  --output "$HT_V26_NATIVE"

python3.12 -I -S -B tools/current_runtime/rankn_mul_layout_r41_v1/native.py \
  --client "$HT_V25_CLIENT" --binary "$HT_V26_NATIVE/heptatorch" \
  --expected-image-sha256 5aabb9f0d8e0de8f52a8182ccd7f6be27bb8f978110583082e75f3c7bf697a74 \
  --output "$HT_V26_LAYOUT_RESULT"
```

The last command runs all 16 frozen cases and exits with code 2 on V26r4 because ten distinct-input cases remain unsupported. Its output retains all successes, failures, cleanup and replay records. A source/cold build success alone does not assert numerical qualification.

## Evidence

[Qualification](QUALIFICATION.json) binds the complete source, image and actually executed populations. The [R4 observation archive](../../../artifacts/current_runtime/rankn_mul_layout_r41_v1/v26-r4-raw/REPORT.json) preserves 703 files across all eleven accepted output trees, plus the frozen observation closure and command/terminal records. The previous baseline, R1, R2 and R3 full archives remain alongside it, including every preserved failure. The historical 2,130-case report and independent raw-frame postcheck are in [evidence](evidence/legacy2130-postcheck.json). The [complete original-regression archive](../../../artifacts/current_runtime/rankn_mul_layout_r41_v4/original-regressions-raw/REPORT.json) contains all 14,663 accepted result files (185,116,225 raw bytes), including the original seven groups and 2,130/14 regression, with a compressed member index and local readback verification.

The exact historical seed transitions can be reproduced independently with the same client and image:

```bash
python3.12 -I -S -B tools/current_runtime/rankn_mul_layout_r41_v1/strided-seed-transition2/native.py \
  --client "$HT_V25_CLIENT" --binary "$HT_V26_NATIVE/heptatorch" \
  --expected-image-sha256 5aabb9f0d8e0de8f52a8182ccd7f6be27bb8f978110583082e75f3c7bf697a74 \
  --output "$HT_V26_VIEW_SEED_RESULT"

python3.12 -I -S -B tools/current_runtime/rankn_mul_layout_r41_v1/leaf-strided-seed-transition2/native.py \
  --client "$HT_V25_CLIENT" --binary "$HT_V26_NATIVE/heptatorch" \
  --expected-image-sha256 5aabb9f0d8e0de8f52a8182ccd7f6be27bb8f978110583082e75f3c7bf697a74 \
  --output "$HT_V26_LEAF_SEED_RESULT"
```
