# Complex plain queries and F32 SumBackward0 on the cumulative native runtime

This scoped HIA increment replaces four existing whole functions on the published 46ec cumulative runtime. It keeps all 4048 function signatures, all 42 native units, every function owner and its order, all imports and exports, the complete 14-module public client, and all 14 resource limits unchanged. The source-level and native external call census increases from 20484 to 20487.

The three Complex64/Complex128 changes admit `.grad` and `.retains_grad` queries only after the existing complete plain, untracked complex descriptor and owner validation. They preserve the cumulative F64, self-multiplication, tracked view, Saved Copy, and partial-command branches. The fourth function restores the existing SumBackward0 classification for the exact F32, scalar, kind-7 sum domain. It reuses metadata already read by the native query and adds no calls or public protocol frames.

## Reproduce the source and native qualification

Use a checkout containing the two published parent namespaces. The build restores their exact committed source inputs, applies the four whole functions, physically reverses all 60 files to the 46ec parent, and runs the original 42 native compiler processes plus the native linker. It verifies every native object and the entire final image against the independently qualified 7a3207f1 image.

```sh
python3 -I -S -B tools/current_runtime/complex_plain_query_joint_r44_v1/run.py --repository REPO --compiler COMPILER --linker LINKER --torch-python TORCH_PYTHON --output NEW_OUTPUT --source-inputs-sha256 SOURCE_SHA256 --qualification-inputs-sha256 QUALIFICATION_SHA256
```

Use the exact index hashes in EXECUTION.md and fresh output directories. EXPECTED.json fixes the compiler and Image16 linker, all 60 resulting source files, the unchanged active client14, all 42 native objects, and the final image. The parent indexes and their published commit are fixed in BASE.json. No historical native parent builds run.

The public command performs a fresh native build, runs the original grouped-gradient 103 controls, and executes the unchanged 35-case query worker independently with actual Torch and the new native image. The original parent native observations remain complete frozen baseline evidence. The 103 controls preserve all numerical dictionaries, 94 actual rejected-frame checks, all eight owner tables, all 84 descriptor words, exact failed-frame pointer rollback, lifetime cleanup, and independent raw/wire replay.

## Exact qualification boundary

The original query matrix remains **31/35**, with **four failures preserved**. All 21 plain complex query cases, both actual F32/F64 view-backward cases, and the remaining supported F32/F64 cases match the complete Torch observations. The four remaining cases are Complex64/Complex128 requires-grad factories: the public constructor rejects two cases in Python, and direct opcode97 rejects the other two with native status5. This increment does not claim Complex autograd, those four cases passing, or the original35 subsystem qualification.

Separate complete reports record the same-image F32 221+112, F64 234+16+16+72, SGD and low-rank controls, Copy grad_fn36, Saved Copy204, original focused192, and original2130 plus14 protocol controls. Counts from overlapping suites are not added into a unique test total. Their original inputs, numerical expectations, owner and wire predicates remain fixed. The old 30/35 result, the source-generator declaration-order failure, and the pre-case Saved204 source-schema rejection are retained as failures, alongside the complete reversible corrections.

The source is HIA; the Python client performs protocol handling. This finite successor does not establish a full PyTorch rewrite and does not promote the repository default runtime.
