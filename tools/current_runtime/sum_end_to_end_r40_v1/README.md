# Sum overloads: source to fresh native qualification

This entry reconstructs the published sum overload implementation from the pinned 3,935-function source basis. It applies the integration, query5, query6, Node12 and sum layers, reconstructs all 41 compilation units, compiles them with the pinned native HIA compiler and linker, then executes the unchanged original12 and frozen32 populations against the new image and complete thirteen-module frontend.

## Run

Use an absolute checkout path, the complete pinned basis directory, the exact compiler/linker below and a new empty output path. Run unoptimized Python with isolated mode, disabled site imports and disabled bytecode writes.

```sh
/usr/bin/python3 -I -S -B /absolute/checkout/tools/current_runtime/sum_end_to_end_r40_v1/run.py \
  --repository /absolute/checkout \
  --basis /absolute/complete-3935-basis \
  --compiler /absolute/toolchain/stack-module-compiler \
  --linker /absolute/toolchain/stack-linker-session \
  --inputs-sha256 INPUTS_SHA256_FROM_THE_REVIEWED_PUBLICATION \
  --output /absolute/new-sum-run
```

The input digest is the SHA-256 of this directory's INPUTS.json. The publication map records its complete bytes and digest. No path is inferred from an old test result. The entry does not download tools or regenerate frozen expected results.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Basis runtime.hepta | 12938614 | 60b7dfe2d6912605bc64a903cdcb71511c491f06c868869d29b1cafe329012a2 |
| Basis manifest.json | 8900 | 513cc4d321c352710b43d12a30e4c6b0b39868fea934db7a4302679850961d86 |
| Native compiler | 729088 | b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f |
| Native linker | 450560 | 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68 |

The basis must also include every manifest-named source unit. The entry validates all input resources before running phases and checks complete bytes plus nine physical identity fields again at completion.

## Results and invariants

A successful report has status PASS_SOURCE_COLD_NATIVE12_AND_SUM32. It requires the exact 3,941-function, 40,494-block, 182,149-instruction target and all 45 expected cold products. All 41 compiler invocations and one linker invocation are fresh. The fourteen fixed limits remain unchanged; the ELF has exactly 32,768 external calls.

The sum source inverse must recover all 45 parent source files. The frontend inverse must recover all thirteen parent modules. The existing 97 frontend decoder controls are run before the sum frontend layer. The new image then runs every original12 case and every frozen32 sum case, including their lifetime checks and complete saved-wire replay. Comparisons preserve field presence, node names, scalar types, exact floating representation and signed zero; no tolerance is added.

The entry and cold plan are exact literal adaptations of the published Node12 entry and plan. Both adaptations verify their complete forward and inverse transformations. Each phase binds its actual argv, empty PATH environment, timeout, terminal receipt and full stdout/stderr. The report records native products, case populations and resource identities without transferring qualification from another binary.

The output explicit-products.json binds the image, complete runtime source, manifest, build report, cold report and frontend index. Later workloads can consume those explicit paths and verify their digests.

## Scope

This entry qualifies the named sum and Node12 populations on its freshly compiled target. The separate original2,130 numerical and14 protocol report remains tied to its recorded image. It does not run Torch, use the network, alter production defaults, or claim full PyTorch coverage. All17 full-rewrite gates remain HOLD until their own acceptance evidence is complete.
