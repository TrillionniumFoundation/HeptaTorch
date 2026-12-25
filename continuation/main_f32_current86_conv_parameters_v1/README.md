# Conv mode and post-mode parameter projection

This is an independent SOURCE candidate layered on the complete remaining-nine CFG producer. It changes only `capacity_f32_conv2d_forward_body_r46_v1` in `scan3920v1_19`. It preserves the 64-module layout, all 4,396 runtime function signatures, the other 4,395 complete function bodies, all imports and exports, the module graph, and the separate public package of 14 complete Python files.

## Complete source result

| Property | Remaining-nine parent | This candidate |
| --- | ---: | ---: |
| Runtime source bytes | 15,386,644 | 15,385,328 |
| Runtime functions | 4,396 | 4,396 |
| Blocks | 44,803 | 44,803 |
| Instructions | 208,973 | 208,973 |
| Modules | 64 | 64 |
| External source calls | 24,242 | 24,242 |

The candidate logical runtime identity is Git blob `a3c54f39b4e1e330969f0a24850ca2002a98cf65`, SHA-256 `e8e8a446ff3b1c7f8d202653c6bf904609edba924923ddc1894eecbd1bc6fabb`. The producer reconstructs the complete runtime from fixed source inputs and writes it as a physical output. This identity is not a claim that a compiler or native image has run.

Exactly three source files change: the aggregate, unit19, and the manifest. The other 79 source files and all 14 public client files retain their exact bytes. All 82 source files reverse completely to the parent. Unit19 retains 105 definitions, 112 imports, and 217 signatures.

Mode projection removes ten dead mode block parameters and their 29 incoming arguments. Post-mode projection removes eleven distinct dead nonmode parameters and 32 incoming arguments. The entry ABI, all 36 helper blocks, all 97 ordered calls, noncontrol operations, branch conditions, and successors remain unchanged. The whole helper goes from 26,658 bytes through 26,060 to 25,342. The 1,316-byte reduction is a source measurement; no native image-size benefit is asserted.

## Executed SOURCE contract

The production program first invokes the complete parent `read_source`. It then reads the actual 82 parent source files, the separate public client14, and all five fixed parent after files. It invokes the original `MODE_TRANSFORM.conv_projection`, verifies the complete intermediate helper, and invokes the original `POST_MODE_TRANSFORM.post_mode_projection`.

The original liveness producer, independent fixed-point solution, original parameter verifier, complete proof JSON, complete historical mode projection, current full caller bodies, owner and typed contracts remain required. Both original historical `verify_history` functions run unchanged, retaining their original failures. The original standalone 4,375-function parent/build routes remain historical evidence. The current source is admitted by the complete remaining-nine parent and by the unchanged builder on both current physical source trees.

All 451 original runtime inputs are retained. The complete new input lists 499 files, 64 Python files, and 77,874,031 bytes. All 43 original capsule files have explicit publication paths. The old 14 builder limits, including the 64-object and 16 MiB image limits, remain unchanged.

## Interface

`bind(repository, input_path, input_sha256)` returns six slots:

`root, parent_module, reader_module, remaining_binding, input_value, input_fact`.

`run_source` and `read_source` consume those six slots, followed by seven existing directories and one independent output directory: fourteen positional arguments in total. The directory order is:

`recovery_output, source_output, client_output, adamw_output, fourteen_output, conv_output, remaining_output, output`.

The output contains `source82/`, `client14/`, and the complete `REPORT.json`: 97 files. The stopped reader recomputes the entire result and compares both its full JSON value and encoded bytes. Existing whole-file reader bounds remain unchanged.

Run the producer with actual CPython 3.12 isolation:

```text
python3.12 -I -S -B apply_source.py --mode run|read
  --repository REPOSITORY
  --input INPUT --input-sha256 SHA256
  --recovery-output RECOVERY --source-output SOURCE
  --client-output CLIENT --adamw-output ADAMW
  --fourteen-output FOURTEEN --conv-output CONV
  --remaining-output REMAINING --output OUTPUT
```

The final input SHA-256 is `4fb70539cc5242fd172455e9d6e78ae06c293f106717fc61e51280bd17b89808`. Use a fresh output for run, and the exact completed output for read.

## Review and remaining boundaries

The author completed 37,616 hosted JavaScript source predicates, whole-read 502 inputs totaling 78,090,332 bytes, and sealed the complete result. `review_entry.js` exposes `Function(entryRaw)()(IO, H)` for an independent replay that reconstructs all source from the declared complete inputs and compares the entire sealed finding.

The independent finite peer covers the unchanged production program and the earlier interface draft. Its report explicitly predates the final aggregate, manifest, and input; it is not presented as a full final-input replay. The final author review and future root replay cover those fields separately.

No CPython SOURCE execution, compiler, linker, native runtime, Torch execution, new workflow, or new runtime test population was performed for this candidate. No prior numeric qualification or standalone capsule image-size measurement transfers. Pool and Dropout/IndexedAdd are separate read-only planning tasks and are not included here.
