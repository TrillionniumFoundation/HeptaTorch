# Cumulative Saved Copy runtime with expanded local state-word helpers

This entry composes the exact 4016-function cumulative runtime and its final 14-module Python protocol client with 32 byte-identical local HIA state-word helpers. It rewrites 10650 existing calls and adds 32 external helper dependencies, reducing external relocations from 31102 to 20484. The result contains 4048 functions across the same 42 native units. All original function owners, relative positions, exports and all 14 resource limits remain fixed. New helper exports are explicit.

The source is HIA. The Python client marshals native requests and returns native results. The final reduction dtype hint comes from metadata already read by the reduction call; it adds no native frames. Numerical arithmetic stays in the native runtime.

## Restore the exact parent and build

Use the repository's frozen parent source entry to create an independent 60-file source directory. The public input index is fixed at e2291f21f63997e900c955e1af35f47283160c770c95e529be07208247266ae9.

```sh
python3 -I -S -B tools/current_runtime/cumulative_f64_saved_entry_r43_v1/public/build.py --repository REPO --output PARENT --variant tracked_saved --restore-only --inputs-sha256 e2291f21f63997e900c955e1af35f47283160c770c95e529be07208247266ae9
python3 -I -S -B CAPSULE/build.py --parent PARENT/candidate --output COLD --compiler COMPILER --linker LINKER --inputs-sha256 SOURCE_SHA256
python3 -I -S -B CAPSULE/tests/run.py --cold COLD --output TESTS --inputs-sha256 QUALIFICATION_SHA256
```

Use fresh output directories. BASE.json pins all 60 parent files and the 14 active client modules. EXPECTED.json pins all 60 resulting files, the complete source proof, all 42 native object files, the final native image and both toolchain executables. SOURCE_INPUTS.json and QUALIFICATION_INPUTS.json are the hash-locked public entry indexes; exact command values are provided in EXECUTION.md.

The source producer verifies complete whole-file and whole-function inverses. The build invokes all 42 native compiler processes and the native linker, verifies their exit status and complete streams, and reads every output object and the image in full. The public test entry runs 44 grouped F64 gradient-descriptor cases, 43 protocol cases and the original 16 malformed protocol cases. It preserves the original numerical comparisons, complete owner observations, failed-frame pointer rollback and raw native replay.

Additional same-image F32, F64, SGD, Saved Copy and original regression executions are recorded separately in the checkpoint. Counts from overlapping suites are not combined into a unique case count. This finite qualification does not establish the full PyTorch rewrite, all Copy contracts or all original35 subsystem gates; it does not promote the default runtime.
