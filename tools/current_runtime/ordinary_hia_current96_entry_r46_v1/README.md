# Assemble and cold-build the current HIA source

This entry composes the published all64 parameter projection, the Mean overload/client v4 change, and the omitted-Mean backward marker repair into the exact current 82 source files and 14 client files. The runtime has 4,415 functions, 64 typed compilation units and 24,227 external calls. All fourteen original build limits remain in force.

## Assemble the source

Use CPython 3.12 or newer from a complete repository checkout:

```sh
python3 -I -B -S tools/current_runtime/ordinary_hia_current96_entry_r46_v1/assemble_current.py --output /tmp/heptatorch-current96
```

Choose a fresh output directory. The command first executes all three published package replays, then replaces the two complete Mean function bodies, installs all fourteen client v4 files, and applies the unchanged marker transform to owner02 and the runtime. The marker application verifies the complete previous 82+14 identities and a full inverse before installing the final manifest. It checks every resulting file against FINAL96.json and checks all typed definitions, exports, imports, owner assignments and the dependency graph with the original builder.

The resulting source tree is /tmp/heptatorch-current96/source82. The current Python client is /tmp/heptatorch-current96/client14. Keep these directories distinct: source82 also retains its original source-snapshot client files; client14 is the current public client for the new image.

## Perform a fresh native build

Supply the pinned x86-64 HIA compiler and linker listed in INPUTS.json:

```sh
python3 -I -B -S tools/current_runtime/ordinary_hia_current96_entry_r46_v1/assemble_current.py --output /tmp/heptatorch-current96-cold --compiler /path/to/stack-module-compiler --linker /path/to/stack-linker-session
```

The command invokes the unchanged original builder, executes all 64 compiler processes and one linker process, checks the original stack and size limits, and verifies the complete linked image against the recorded 16,433,152-byte image. No compiled objects are reused. The native executable is written to cold/heptatorch beneath the output directory. This build command does not execute the resulting image or PyTorch.

All stage stdout and stderr are saved in logs/. REPORT.json states which stages actually ran. The assembler requires an absent output directory and never modifies either input package. Use --all64-package, --mean-package and --marker-package only to select copies with exactly the pinned package identities.

## Scope

This entry makes the current source and cold build reproducible from the published increments. The source includes the bounded Mean/client v4 lifetime fix and the omitted-dimension Mean backward validation repair. The expected image is SHA256 1d25bfc9960cd8caff620a71fd06b4cab3fa62b60e387a5f33b5bb9dbe2e50ca. The original generic dimension validator and all fourteen original limits are preserved. The previous eight entry files are archived in the marker package, together with the complete assembler code inverse. Tensor.item client v5 work is a separate increment. Full PyTorch API, device, dtype and behavioral parity remain subject to the repository's complete acceptance matrix. SOURCE admission and native behavior qualification are recorded separately; this entry does not infer them from a successful build.

## Finalizer client bridge candidate

This entry adds the exact current96 finalizer client bridge after the original Mean marker. The original 82 HIA files, 14 limits, compiler/linker pins and expected native image are unchanged. The bridge dependency runs only its offline static replay. This derived entry has not been run as a whole; its actual SOURCE, cold and behavior bindings remain separate.
