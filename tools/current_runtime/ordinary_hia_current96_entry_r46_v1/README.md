# Assemble and cold-build the current HIA source

This entry composes the published all64 parameter projection and the Mean overload/client v4 change into the exact current 82 source files and 14 client files. The runtime has 4,415 functions, 64 typed compilation units and 24,227 external calls. All fourteen original build limits remain in force.

## Assemble the source

Use CPython 3.12 or newer from a complete repository checkout:

```sh
python3 -I -B -S tools/current_runtime/ordinary_hia_current96_entry_r46_v1/assemble_current.py --output /tmp/heptatorch-current96
```

Choose a fresh output directory. The command first executes both published package replays, then replaces the two complete Mean function bodies in the runtime, applies the full owner and manifest, and installs all fourteen client v4 files. It checks every resulting file against FINAL96.json and checks all typed definitions, exports, imports, owner assignments and the dependency graph with the original builder.

The resulting source tree is /tmp/heptatorch-current96/source82. The current Python client is /tmp/heptatorch-current96/client14. Keep these directories distinct: source82 also retains its original source-snapshot client files; client14 is the current public client for the new image.

## Perform a fresh native build

Supply the pinned x86-64 HIA compiler and linker listed in INPUTS.json:

```sh
python3 -I -B -S tools/current_runtime/ordinary_hia_current96_entry_r46_v1/assemble_current.py --output /tmp/heptatorch-current96-cold --compiler /path/to/stack-module-compiler --linker /path/to/stack-linker-session
```

The command invokes the unchanged original builder, executes all 64 compiler processes and one linker process, checks the original stack and size limits, and verifies the complete linked image against the recorded 16,433,152-byte image. No compiled objects are reused. The native executable is written to cold/heptatorch beneath the output directory. This build command does not execute the resulting image or PyTorch.

All stage stdout and stderr are saved in logs/. REPORT.json states which stages actually ran. The assembler requires an absent output directory and never modifies either input package. Use --all64-package and --mean-package only to select copies with exactly the pinned package identities.

## Scope

This entry makes the current source and cold build reproducible from the published increments. The source includes the bounded Mean and client v4 lifetime fix. Tensor.item client v5 work is a separate increment. Full PyTorch API, device, dtype and behavioral parity remain subject to the repository's complete acceptance matrix. SOURCE admission and native behavior qualification are recorded separately; this entry does not infer them from a successful build.
