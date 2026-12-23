# Cumulative 4068 graph with the final ten F64 training functions

This package reconstructs and qualifies the exact cumulative graph with 4068 functions, 42 native units, and 20608 external calls. Its native image is 15409152 bytes with SHA-256 `da8449173764ebf92868e3d244a8ea295fd5a61c43dc70ad258ff9ab4ada3398`. All 14 compiler limits remain fixed. Python performs source verification, protocol transport, and test orchestration; numerical execution uses the native HIA image.

## Fixed public dependencies

Use the complete packages at these Git revisions:

| Package | Git revision | Repository path | Trusted index |
| --- | --- | --- | --- |
| Cumulative wire3 / Complex leaf parent | `b814ed43578c30c1931000aa8421d0c10fe5bcdb` | `tools/current_runtime/cumulative_wire3_complex_leaf_r46_v1` | `INPUTS.json`: 32475 bytes, SHA-256 `09d0311274e47e931be5b895f4c8e6a46459a4c0b87ff1f6538a7906eb43f279` |
| Ten F64 training functions and fixed tests | `3343a51` | `tools/current_runtime/f64_training_dag_r45_v1` | `PACKAGE_INPUTS.json`: 8804 bytes, SHA-256 `4b51a09fa41a7b1c853601e86deb3d6212178ad0db3175a2c6b0f15da8fbc78d` |

The first dependency contains 170 files, and the second contains 58. Both are verified in full before reconstruction. Their source patches and unchanged training workers are reused byte for byte. This successor includes its new manifest, fixed native/client test bindings, and its own qualification evidence.

The initial source60 and client14 inputs are the fixed 4065 base at Git `3b12b57607668efb6e1aa87ee976e7991a088c89`. Every member is pinned in `CONTRACT.json`; use the exact source and active-client directories accepted by the parent package. The parent reconstructs the cumulative 4068 / 20613 graph before this entry applies the ten whole-function replacements.

## Reconstruct source and complete inverses

Use an empty output path. Supply the successor `INPUTS.json` SHA-256 from the publisher's independent handoff as `SUCCESSOR_INPUTS_SHA256`.

```sh
python3 -I -B -S reconstruct.py \
  --base-source /absolute/path/to/base4065-source60 \
  --base-client14 /absolute/path/to/base4065-client14 \
  --parent-package /absolute/path/to/cumulative_wire3_complex_leaf_r46_v1 \
  --patch-package /absolute/path/to/f64_training_dag_r45_v1 \
  --output /absolute/path/to/fresh-reconstruction \
  --inputs-sha256 "$SUCCESSOR_INPUTS_SHA256"
```

The output contains `candidate`, `client14`, physical `reverse-source60` and `reverse-client14`, and the complete parent reconstruction including its physical inverse to the 4065 base. All 60 source files and 14 client modules are verified in both directions. The ten function bodies, their signatures and owner units are checked in full. Unit order, imports, exports, ABIs, positions, all other 4058 function bodies, and all 14 active client modules remain unchanged. Only three units, the aggregate runtime, and its manifest change in this step.

This command performs source reconstruction and structural verification. It starts no compiler.

## Execute the public training and composition acceptance

Supply the exact qualified native image together with its original build directory. `build.json`, the 46 whole products, all 43 input/output process records, and the 43 complete stderr files are required. The public entry verifies them and the actual supplied source60/client14 before running either suite. The native build was performed once with 42 fresh object compilations and one link; objects were not reused.

```sh
python3 -I -B -S run.py \
  --native /absolute/path/to/qualified-cold1/heptatorch \
  --source /absolute/path/to/fresh-reconstruction/candidate \
  --client14 /absolute/path/to/fresh-reconstruction/client14 \
  --patch-package /absolute/path/to/f64_training_dag_r45_v1 \
  --torch-python /absolute/path/to/pinned-torch-python \
  --output /absolute/path/to/fresh-acceptance \
  --inputs-sha256 "$SUCCESSOR_INPUTS_SHA256"
```

The oracle is the pinned actual PyTorch 2.15.0+cpu build with Git version `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` and the exact SGD source pinned in the contract. The entry reuses the unchanged published runners and workers. Complete inverse checks prove that only the fixed image and active-client metadata changed in their plans and expected inputs.

The entry actually runs:

- Eight F32/F64 training cases with forward, backward, SGD updates, eight steps, and four resumed steps. It checks 6640 numerical fields, 208 owner audits, and 16 fresh native wire replays. Gradient assignment is not used.
- Fifty-two F64 composition cases against newly executed Torch. It checks 996 numerical fields and 52 fresh native wire replays.

The fixed tolerances remain F32 atol 1e-6 / rtol 2e-5 and F64 atol 2e-13 / rtol 2e-12. Both suites passed on this exact image with maximum absolute difference zero before publication; the public command records its own new results and complete traces.

## Six numeric gates and retained failures

The same native image and exact wire3 client14 have independently passed all six original gates: F32 original221 plus ordinary112; CopyGradFn36; Group103; Saved204; broad192 plus original2130 and14; and F64 selection234, owner16, protocol16, and regression72. Their original assertions and numeric workers were preserved. No grade from a previous image is transferred.

The public training/composition command verifies the packaged six-gate evidence but does not execute those six gates again. Its report explicitly sets `numeric_six_reexecuted_in_this_entry` to false. The package contains their complete reports, bound requests/controllers and inverse derivations, process stdout/stderr, authoritative H records, and an exact inventory of every retained successful raw trace. Large successful raw wire files and repeated native/source copies remain intact at their fully pinned qualification paths.

The first F64 attempt stopped before any numeric case because a historical `CONTROL_INPUTS.json` was missing. Its complete report, original request/controller, derivation, exit-1 authority, and full stdout/stderr are preserved. The exact 58019-byte index was recovered from the fixed public archive, and all 92 controls were copied unchanged into a new directory. The succeeding gate changed only that verified binding and its output path; it passed with the original controller and comparisons.

The published parent package retains its bounded Complex AD, scalar64, protocol, and capacity failures. This ten-function successor does not claim to fix those failures, add scalar `Tensor.add_`, or complete the PyTorch API.

## Verify or export evidence

Evidence uses lossless zlib-compressed, base64-chunked tar files. Every chunk, decompressed archive, and original member has an independent size and SHA-256 pin. All package files are below 1 MiB. Exporting creates fresh files and executes no archived code.

```sh
python3 -I -B -S evidence.py \
  --inputs-sha256 "$SUCCESSOR_INPUTS_SHA256" \
  --output /absolute/path/to/fresh-evidence-export
```

Omit `--output` to verify all bundles without writing an export. See `EVIDENCE_SCOPE.json` for the exact retention scope. Complete training and composition outputs are included. The complete original failure and all H process logs are included; no original files were deleted or rewritten.
