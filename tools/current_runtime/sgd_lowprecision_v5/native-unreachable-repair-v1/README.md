# Low-precision HIA compiler repair and complete original records

The original `015469e5` native build completed 25 compilers and was refused by `scan3920v1_24`. Fourteen source-identical function probes locate the refusal to `r57_sgd_lowp_node_valid_v5`. Removing its sole unreachable 134-byte `old` block preserves every reachable operation and typed edge; the unchanged compiler then emits a complete ELF object.

The full repaired `d9640966` package passes the original 113-file /64-unit source gate: 4,539 functions, 44,722 blocks and 210,815 instructions. Its distinct native run completes all 64 compilers, then the original linker exits 2 with empty output. No repaired executable was produced. All fourteen limits and all original failures remain recorded.

## Restore the exact complete source

From the repository root, choose an absent output whose parent already exists:

```sh
python3 -I -S -B tools/current_runtime/sgd_lowprecision_v5/native-unreachable-repair-v1/RESTORE_REPAIRED_PACKAGE.py --output /absolute/absent/lowp-source
```

The complete 113-file package is restored under `/absolute/absent/lowp-source/package`, including the full 15,789,081-byte aggregate runtime and all 64 source units. The reader reconstructs 224 archive parts, checks all 865 original members, and independently checks every restored PROFILE role. The actual restoration passed in 3.875409 CPU /4.108894 wall seconds under the unchanged 10 CPU /15 wall seconds and 256 MiB bounds; see `portable-restore-v1/REPORT.json`.

The capture is 43,862,532 bytes (SHA-256 `cf77c17ab9c777fb6c37bfdf15669a53a2db935ba45251f2cfbada6eecdb15b3`), containing 250,931,853 decoded bytes. It includes complete original source versions, tools, objects, controller inputs and execution streams. The large aggregate is supplied losslessly through this capture: a direct blob-creation attempt and follow-up read did not return its verified identity. `SOURCE_RUNTIME_TRANSPORT.json` preserves those results without inferring a provider failure reason.

Restoration runs no compiler, linker, source VM, native application or Torch process. The source job 11116 remains UNKNOWN. This package grants no complete PyTorch qualification.
