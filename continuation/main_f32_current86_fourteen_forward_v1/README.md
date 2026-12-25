# 4395 fourteen-forward SOURCE producer

This package applies the complete original fourteen-forward source transform after the verified main F32 + current86 + AdamW composition. It materializes a distinct source candidate. It does not compile a native image or transfer any existing numerical or compatibility qualification.

## Fixed result

| Item | AdamW parent | Fourteen-forward candidate |
| --- | ---: | ---: |
| HIA functions | 4394 | 4395 |
| Blocks | 44920 | 44885 |
| Instructions | 209319 | 209214 |
| Source units | 64 | 64 |
| External calls from complete source | 24330 | 24285 |
| Aggregate bytes | 15390990 | 15401478 |
| Public client files | 14 | 14 |

The candidate runtime is Git blob `7dee57469e7c4739eb13df33f03130d7dc7f70fb`, SHA256 `c02f840a0384d41b9d17100c33c362658c70f4f2eb7397737d53dd7bb04372a2`. The final 14 client files are all byte-identical to the AdamW parent and total 344707 bytes.

Only runtime.hepta, source/manifest.json, and silu_inplace_f32_forward_v1.hepta change. The other 79 source files remain byte-identical. Ten complete old function bodies are replaced and one helper is appended. The other 4384 old bodies, all 4394 old function headers and owners, the six existing forward wrappers, all nine current86 repairs, and the AdamW reduce body and complete unit19 remain unchanged.

The SiLU unit has 170 definitions and 86 imports (256 signatures), 1557 blocks and 5996 instructions. Its maximum block parameter count remains 13. The fully inlined native_f32_silu_inplace_word_v1 import is removed only from this unit; its original global definition remains. All module dependency edges remain unchanged, including scan3920v1_05 through the other 34 imports.

## Production verification

The producer first invokes the complete original AdamW read_source with all ten original arguments. That reader retains the merged-client, 4393-source and actual-main-recovery ancestry. New output is independent of every verified tree.

The original main builder and J.verify_fourteen_scope operate on the complete original 4374 source in recovery_output/parent82. The unchanged current builder checks the complete physical 4394 and 4395 trees. T.transform_fourteen is executed and all six returned values are checked against their fixed complete original bodies and proofs. Its effect-equivalence and full-inline proof JSON files are re-encoded and compared byte-for-byte. T.verify_optin5_scope also examines the complete actual 4394 and 4395 definitions; only the expected total definition count changes for these two explicit populations. No original root, caller or function gate is removed.

The original public14 importer executes on the final physical client tree. Its complete stable import/export/signature facts must equal the AdamW parent's facts. This is SOURCE verification and does not invoke a Tensor numerical operation.

## Python API and CLI

`bind(repository, input_path, input_sha256)` returns `(root, A, R, adamw_binding, I, input_fact)`. `adamw_binding` is the original six-slot AdamW binding.

`run_source` and `read_source` each accept eleven positional arguments: the six returned slots, then `recovery_output`, `source_output`, `client_output`, `adamw_output`, and `output`.

Required prior physical directories are the original recovery output (containing parent82), the 4393 union output (containing source82), the merged-client output (containing client14), and the verified AdamW output (containing source82 and client14). They remain separate. The new output contains source82, client14 and REPORT.json: 97 complete files.

```sh
python3.12 -I -S -B continuation/main_f32_current86_fourteen_forward_v1/apply_source.py \
  --mode run --repository ROOT \
  --input ROOT/continuation/main_f32_current86_fourteen_forward_v1/input.json \
  --input-sha256 e593eb65b50bbb31e323b536d7d8c60943070d78536f73803bfe80470755e73c \
  --recovery-output ORIGINAL_RECOVERY --source-output ORIGINAL_4393 \
  --client-output ORIGINAL_CLIENT --adamw-output ORIGINAL_4394 \
  --output FRESH_FOURTEEN
```

Run the same command with `--mode read` after the producer stops. Readback reconstructs every complete output, recomputes all original SOURCE checks, and requires both exact report bytes and whole JSON-value equality. The producer report status is PASS_COMPLETE_FOURTEEN_FORWARD_PUBLIC_SOURCE_ONLY; the complete reader returns PASS_COMPLETE_STOPPED_FOURTEEN_FORWARD_PUBLIC_SOURCE_READBACK.

## Hosted replay and publication

`review_entry.js` is callable as `Function(entryRaw)()(IO,H)`. It whole-reads the fixed runtime and evidence, reconstructs the complete source chain, and compares the new finding byte-for-byte with complete-hosted-finding.json. The author run completed 44162 predicates over 359 complete files totaling 71332572 bytes. It did not execute CPython. Old parent and peer findings are read with their full identities; their previous root replay counts are not counted as new execution.

The runtime has 352 fixed files, including 40 Python files, totaling 70763846 bytes. The 42 original files under tools/current_runtime/ordinary_f32_capacity_fourteen_forward_r46_v1 are explicit publication payload. Their immutable blobs being readable is not treated as proof that those paths already exist on the continuation branch. The corrected AdamW READY 2bff454d binds its published 49-file original capsule closure. The root seed files are already published and remain frozen.

## Scope and limits

All fourteen original builder limits remain unchanged, including 64 objects and the 16 MiB image limit. Source units and source call counts are not a successful link or physical relocation result. The original independent main capsule's image or saving claims are not transferred. The previously successful standalone F64 profile and the fixed main export keep their own qualifications.

Actual CPython SOURCE execution, compiler/linker processes, complete physical build products and native numerical tests remain pending for this 4395 candidate. No logs or artifacts were requested, no refs were written, and no additional protocol or memory tests were added.
