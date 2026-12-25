# F32 Shrink forward sharing: isolated source and cold-build result

This capsule adds Hardshrink and Softshrink to the existing private F32 ELU/CELU/GELU forward helper. It preserves the original parameter checks, allocator and layout calls, per-element phase and math calls, graph construction, and failure paths. Both original function ABIs and their owner remain unchanged. No function, import, or module dependency is added. The complete existing input contract restricts this path to F32 tensors with rank at most four and the two real Shrink kinds.

The original 65 cold-build steps completed. Unit 16 executable text decreased by **600 bytes**. The final ELF remained **16,777,216 bytes**, with no free image space. The other 63 object files are byte-identical to the parent. This result provides **no image-size saving** and does not close the cumulative capacity blocker. No native or Torch behavior was executed for this candidate, and the parent's 3,918 behavior results are not inherited.

## Restore and verify

Keep the fixed `ordinary_f32_api_conv_frac_adam_r46_v1` parent namespace beside this namespace. Its complete 144-member namespace is pinned by `PARENT_NAMESPACE.json`; an incomplete index copy is rejected.

```sh
python3 -I -B -S rebuild.py --output /fresh/shrink-source
```

For a separately supplied complete parent namespace, add `--parent-namespace /path/to/ordinary_f32_api_conv_frac_adam_r46_v1`. The output must not already exist. This default command restores the whole parent capsule and its nine inverse trees, applies both complete function changes, replays all effect and caller-scope proofs, verifies all 82 source files and 14 unchanged client files, and reconstructs the exact parent source tree. It does not compile or execute the native program.

## Optional exact cold rebuild

```sh
python3 -I -B -S rebuild.py --output /fresh/shrink-cold --build-native
```

This separately requested build uses the parent's pinned compiler and linker, preserves all original 14 limits and the full module dependency graph, reconstructs the complete link request, and requires all 64 object files plus the final ELF to match the original stored products. It does not execute a native or Torch behavior test.

`LOCK.json` fixes every capsule member. `PATCH.json`, complete before/after functions, and `REBUILD_WHOLE_INVERSE.json` preserve the exact source and public-runner inverses. `HISTORY.json` retains the source/cold record identities and the independent rejected Pool experiment with its measurement failure. Complete original logs remain in the referenced internal handoff. Public provenance removes private execution paths without changing HIA or client bytes.

This unit-16 helper overlaps the earlier pure-expression candidate. The six/fourteen-forward helper is a different function in a different unit. Assembly with any capacity candidate must check complete before bodies, original owners and ABIs, imports and all limits, and obtain a new actual combined cold-build result. Isolated byte deltas do not establish a combined link result.
