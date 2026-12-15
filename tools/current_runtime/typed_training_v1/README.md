# Complete typed training application

The current source chain is guarded2191 → opcode229 SGD2198 → IEEE2201 → read-only typed views2203 → empty backward2210. The coordinator reconstructs the fixed parents, verifies every complete source inverse, and cold-compiles the whole final native application.

```sh
python3 -I -S -B tools/current_runtime/typed_training_v1/build.py \
  --compiler "$HIA_COMPILER" --linker "$HIA_LINKER32" \
  --linker-image16 "$HIA_LINKER_IMAGE16" --output "$TRAINING_BUILD"
```

The original linker remains required for the unified2191 parent. The final application uses the separately pinned image16 linker and its maintained portable wrapper, preserving the original compiler, module, object, stack, ABI and process checks. The final8,396,800-byte executable exceeds the old8MiB image limit by8,192 bytes.

| Complete artifact | SHA-256 |
| --- | --- |
| Final2210 source | `d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58` |
| Final native executable | `3a5eacb3972e825db55d274d13e439240b6d07e3581378c523230fffd2457b73` |
| Original linker | `8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417` |
| Image16 linker | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

## Inputs and observed reconstruction

The default reconstructs the unified parent through its existing constructors. Optional `--source2019`, `--source2077`, `--original1572` and `--ca-bundle` are forwarded to that process. Alternatively, `--unified-source` accepts only the exact complete guarded2191 source and explicitly records its reuse.

Each stage retains stdout, stderr, exit status, source admission and whole source. The coordinator binds declared inputs, upstream headers and licenses, registry and partition inputs, every final compilation unit and the native tools. It supports explicit paths, repository-relative paths, symbolic input names with a declared path, and SHA-only partition entries. All reported inputs are rechecked after the final build. Automatic discovery of every transitive dependency in older parent constructors is not claimed.

Both modes were actually executed successfully. The reconstruction run used exact2019 and2077 input sources, freshly reconstructed2071 and2191, then composed and cold-built2210. Both paths completed with40 final units and41 native processes and reproduced the final hash above. The first reconstruction attempt exposed a symbolic input-map path error; it was fixed and the full reconstruction path was rerun successfully.

The older `observed-build.json` is the earlier2203 coordinator checkpoint. `observed-training2210.json` preserves the first incomplete execution and its temporary-file loss. The newly completed recovery execution is bound by `complete-integration2210.json` and `retained-artifacts2210.json`.

## Runtime observations

The complete120-case actual-Torch SGD comparison passed on the final2210 executable:480 defined-gradient updates,240 None-gradient skips,1,440 complete Owner rollbacks and7,680 frames. Each case retains four published gradients and fully reclaims its objects. The maintained Owner reader reconstructed all9,720 snapshots, representing6,794,513,280 cumulative raw bytes, from1,602 manifests and1,576 blocks. Independent corruption controls rejected modified block bytes, missing block references and missing witnesses.

Additional executions on the same image passed12 shared-leaf backward cases,52 IEEE cases,8 family-isolation cases,6 layout/backward interleaving cases, and44 original Add/view-chain cases against a newly executed30-case Torch reference. The IEEE gate observes all65,536 raw16 values for each covered dtype/opcode. Empty-gradient lifetime tests passed4 leaf and12 chain cases,100 backwards and2 unchanged original empty-view refusals.

After recovery, a new complete284 execution passed on the same2210 image: 1,174 backward calls, 2,026 complete transaction rollbacks, 12,362 frames and 17,428 full Tensor images. The previous267-case partial run remains an incomplete historical observation.

The complete aggregate now reports `PASS_TYPED_TRAINING_OBSERVED_TORCH`. It binds135 complete records, all120 SGD cases, all9,720 Owner readbacks, empty16, branching12, IEEE52, finite284, isolation8, interleaving6, fresh actual30 and native44 to the same cold-built executable. SGD reused the fully retained actual v2 backward-origin reference; branching, IEEE and fresh30 executed actual Torch again after recovery. The default private-reference mode separately rejected missing private dependency evidence and created no success report. Local support dependencies were not fully isolated, so the stronger private-reference status is not claimed.

## CI and retained evidence

`.github/workflows/hia-typed-training.yml` builds the compiler and both linkers from pinned source, reconstructs the application, checks a private reference dependency graph, collects fresh actual Torch120 observations, executes all native120 cases, reads every Owner snapshot, runs backward and empty-gradient regressions, and performs the aggregate check. Full builds, observations and partial failures are uploaded even on failure. Publishing a workflow does not establish a successful CI run.

Before the host disconnected, the first final120 and general-regression raw files were lost from temporary storage. The recovery execution has now durably retained all12,036 new runtime evidence files: 195,531,008 logical bytes in `HeptaTorch_Training2210_Complete_Integration_20261215_d911.tar.gz` (29,343,435 bytes; SHA-256 `f27e4482ae6b1a22bb8ff4888f32b9aa0ab403c4295d74831b6e579412f89b2e`). Every archived file was read back and compared byte-for-byte with its original, and the exact file census matched. The complete native cold build is retained separately. Artifact identities and Library records are in `retained-artifacts2210.json`.

This result is a functional Half/BF16 SGD step with gradients from the supported backward path. Owned optimizer state and momentum are implemented separately as the2260 candidate in `../typed_owned_sgd_v1`; its qualification remains separate from this2210 result. Dampening, weight decay, Nesterov, maximize, foreach/fused APIs, other devices and whole-PyTorch completion remain open. This package does not change canonical800, default integrated1409 or inherit their original35/F64 qualifications.

## Recovery checkpoint

After the temporary-directory reset, the exact final2210 application was cold-built again in a single retained build tree. The complete256-path build, including all declared inputs, was stored as162 verified content objects in `HeptaTorch_Training2210_Native_20261215_d911.tar.xz` (8,003,288 bytes; SHA-256 `79caf40510807902f4dccc343011a1ba129600b44c34c45da11f0dd2fd2f86dc`) and durably saved in Library. All archive objects and original input files were read back and rehashed. The completed runtime observations above use this exact cold-built image.
