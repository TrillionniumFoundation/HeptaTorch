# F64 partial backward and scalar add_ — frozen 4065 → 4073 layer

This package reconstructs the exact source and client qualified as native 4b52abe7c15dc21e3d0add8881cc9b575d46af1274230fbd279d8bdcb7c7e6f0 (15,433,728 bytes). It contains 4,073 functions in 42 units and 20,650 external ELF calls. It is a separate successor of the published final29bee training layer. Wire3, the 4,139-function semantic union, SGD100, and codec36 are not included or credited here.

## Frozen qualification

| Population | Result on this image | Client contract |
| --- | --- | --- |
| Original graph16 | 16/16 | New automatic opcode58 route |
| Actual training and checkpoint restart | 8/8; 8 steps plus 4 resumed | New client14 |
| Original composition | 52/52 | New client14 |
| Scalar add_ | 60/60; 240 owner audits; 60 full replays | New client14 |
| Partial branch/error order | 20/20; exact messages and gradient side effects | New opcode58 |
| Saved error source names | 42/42; exact complete messages | New opcode58 |
| Tracked Copy Saved source | 8/8; exact CopyBackwards messages | New opcode58 |
| Invalid raw backward atomicity | 2/2; 12 owner audits | New client14 |
| Original Saved controls | 204/204, including 24 failed57 physical rollbacks | Original pinned r44 client14 |

The original Saved204 fixture asserts opcode57 rollback. Its earlier attempt with the automatic opcode58 client remains a failure in the evidence; no assertion was relaxed. The opcode58 partial effects were separately compared with actual Torch. All original failing reports retain their exact bytes and status.

## Source and native reconstruction

Use the already published `tools/current_runtime/f64_training_dag_r45_v1` package (PACKAGE_INPUTS.json SHA-256 4b51a09fa41a7b1c853601e86deb3d6212178ad0db3175a2c6b0f15da8fbc78d). Its documented apply step produces the required final29bee source60. Supply that exact source and its original active client14. All source bytes, module bytes, and the complete dependency are checked before transformation.

Run each command with the published final INPUTS.json digest:

```text
python3 -I -B -S reconstruct.py --base-source FINAL29BEE_SOURCE --base-client14 ORIGINAL_CLIENT14 --training-package TRAINING_PACKAGE --output FRESH_SOURCE_OUTPUT --inputs-sha256 PUBLISHED_INPUTS_SHA256
python3 -I -B -S build.py --source FRESH_SOURCE_OUTPUT/candidate --client14 FRESH_SOURCE_OUTPUT/client14 --compiler PINNED_COMPILER --linker PINNED_LINKER --output FRESH_COLD_OUTPUT --inputs-sha256 PUBLISHED_INPUTS_SHA256
```

Reconstruction verifies all 60 source files and 14 client modules and writes complete reverse copies. Eight existing native functions change relative to final29bee: six query/view/history functions and two partial-dispatch/Saved-query functions. Eight new partial helpers are added. All old native ABIs and owner positions, ordinary opcode57, the original F32 Saved helper, and the ordinary DAG step remain unchanged. The active frontend changes only _tensor.py.

For integration into a later semantic union, use the query-relative two-function/eight-helper transform retained in QUERY_RELATIVE_TRANSFORM.json. Do not overwrite a later union's combined query bodies or inactive-view DAG branch with this package's earlier six query functions.

Cold building starts 42 native compilers and one native linker. It requires complete successful streams, verifies all 46 fixed whole products, and checks the unchanged 14 limits. It does not reuse objects.

## Evidence and repeatable execution

`evidence.py --inputs-sha256 PUBLISHED_INPUTS_SHA256 --output FRESH_EVIDENCE_OUTPUT` verifies and exports every lossless archive member without executing archived content. The archives retain original controls, plans, oracle/native reports, requests, responses, owner observations, fresh replay products, source proofs, cold receipts, and prior failures.

`run.py --native FRESH_COLD_OUTPUT/native/heptatorch --source FRESH_SOURCE_OUTPUT/candidate --client14 FRESH_SOURCE_OUTPUT/client14 --output FRESH_REPLAY_OUTPUT --inputs-sha256 PUBLISHED_INPUTS_SHA256` replays every indexed complete native stream from all nine frozen populations against the exact rebuilt image. It reports stream counts separately from original case counts and does not claim a new Torch run.

`compare.py` provides the unchanged original live Torch CLI controls for graph16, training, composition, branch20, messages42, and copy8. Select one with `--family`, then provide the native, source, client14, Torch interpreter, Torch SGD source file, fresh output directory, and input digest. The original add60, raw atomicity, and Saved204 controllers and complete captures are retained in the archives; their frozen evidence remains distinct from the six CLI populations.

The complete production rewrite registry remains 0/2590 native operators, 0/688 derivatives, and 0/17 subsystems. This package does not claim full PyTorch completion.
