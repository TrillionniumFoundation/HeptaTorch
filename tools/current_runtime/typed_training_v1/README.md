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

The older `observed-build.json` is the earlier2203 coordinator checkpoint. Current2210 observations are in `observed-training2210.json`.

## Runtime observations

The complete120-case actual-Torch SGD comparison passed on the final2210 executable:480 defined-gradient updates,240 None-gradient skips,1,440 complete Owner rollbacks and7,680 frames. Each case retains four published gradients and fully reclaims its objects. The maintained Owner reader reconstructed all9,720 snapshots, representing6,794,513,280 cumulative raw bytes, from1,602 manifests and1,576 blocks. Independent corruption controls rejected modified block bytes, missing block references and missing witnesses.

Additional executions on the same image passed12 shared-leaf backward cases,52 IEEE cases,8 family-isolation cases,6 layout/backward interleaving cases, and44 original Add/view-chain cases against a newly executed30-case Torch reference. The IEEE gate observes all65,536 raw16 values for each covered dtype/opcode. Empty-gradient lifetime tests passed4 leaf and12 chain cases,100 backwards and2 unchanged original empty-view refusals.

The original284-case finite regression was last directly observed at267 completed cases when the execution environment disconnected. Its completion was not recovered, so this revision does not claim a complete aggregate integration pass. CI requires all284 and every other named gate and rejects partial execution.

## CI and retained evidence

`.github/workflows/hia-typed-training.yml` builds the compiler and both linkers from pinned source, reconstructs the application, checks a private reference dependency graph, collects fresh actual Torch120 observations, executes all native120 cases, reads every Owner snapshot, runs backward and empty-gradient regressions, and performs the aggregate check. Full builds, observations and partial failures are uploaded even on failure. Publishing a workflow does not establish a successful CI run.

Before the host disconnected, the2203 cold-build archive and2210 empty-gradient raw observations were durably saved in Library. The final120-case and new general-regression raw files were still only in temporary storage; their archive calls did not execute. Their availability must be verified after reconnecting. Published numerical and readback reports remain on GitHub, but summaries do not replace raw archives.

This result is a functional Half/BF16 SGD step with gradients from the supported backward path. Owned optimizer state, momentum, dampening, weight decay, Nesterov, maximize, foreach/fused APIs, other devices and whole-PyTorch completion remain open.

## Recovery checkpoint

After the temporary-directory reset, the exact final2210 application was cold-built again in a single retained build tree. The complete256-path build, including all declared inputs, was stored as162 verified content objects in `HeptaTorch_Training2210_Native_20261215_d911.tar.xz` (8,003,288 bytes; SHA-256 `79caf40510807902f4dccc343011a1ba129600b44c34c45da11f0dd2fd2f86dc`) and durably saved in Library. All archive objects and original input files were read back and rehashed. This is a new cold-build observation; new runtime observations are being produced separately.
