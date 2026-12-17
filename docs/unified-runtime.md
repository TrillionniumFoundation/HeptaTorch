# Build the combined HIA training runtime

The combined source producer joins the canonical 3,128-function runtime, high-rank leaf-matmul autograd, elementary-function matmul inputs, computed-clone backward, graph-aware F64 fill and partial backward. The explicit math profile selects the tanh implementation. Numerical qualification is recorded for each exact resulting image.

## Source and native build

Use a complete checkout created with `umask 022`. Source indexes require regular single-link files with their declared physical modes.

```sh
make unified-source \
  UNIFIED_MATH_PROFILE=avx2_ha \
  UNIFIED_OUTPUT=/absolute/new/source-output

make unified-runtime \
  UNIFIED_MATH_PROFILE=avx2_ha \
  UNIFIED_COMPILER=/absolute/path/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/image16-stack-linker-session \
  UNIFIED_OUTPUT=/absolute/new/native-output
```

The source-only target reconstructs and checks the complete source. The native target independently reconstructs the source, partitions it, compiles and links twice, and compares every generated source, object, executable, tool, link request and file mode. Output directories are create-only; each invocation needs a fresh destination. The fixed source, tool and native-build checks are performed by the producer.

| Math profile | HIA functions | Complete source SHA256 |
| --- | ---: | --- |
| `baseline` | 3222 | `0b06bce4bcfb890d14ef893e47c86393d8ddc5a2cd1e8750db02fd12549c26fe` |
| `avx2_ha` | 3227 | `629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39` |

The default for these two targets is `baseline`. Select `avx2_ha` for the explicitly frozen AVX2-reference tanh profile. Function counts identify the source population and are not counts of completed PyTorch API contracts.

The compiler SHA256 is `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`. The Image16 linker SHA256 is `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. The native image bound remains 16 MiB.

Both profiles use [the complete ordered producer](../tools/current_runtime/unified_profiles_r126_v1/). Its 633-file lock retains all 614 predecessor input byte identities. It reconstructs each component, checks complete function-body inverses, validates all SSA and calls, and verifies the resulting full source hash.

## Actual regression scopes

[The original 257-case controller](../tests/unified_profiles_regressions257_r126_v1/) runs the unchanged numeric, boundary and nonfinite populations against the completed fixed AVX2 reference. It checks all original observation and comparison code, the complete fixed-reference custody and the explicit image identity. Its output retains the actual child streams and all per-case physical Owner observations.

The component records are [high-rank partial backward](../reports/rankn_partial3207_v1/) and [graph-aware F64 fill](../tools/current_runtime/f64_rankn_fill3219_v2/). Their qualification applies to their own recorded source and image. A newly combined image must complete its own matrix before receiving those claims.

Full PyTorch acceptance continues to use the original declaration, derivative and subsystem requirements in [the complete-contract rules](full-contract-qualification.md).

## Build-entry compatibility

These targets directly invoke the combined producer. The existing rank-N profile registry is itself a frozen input to the 614-file predecessor and remains byte-identical. The two new targets and their variables are insertions in the Makefile; removing those insertions recovers the entire preceding Makefile exactly.
