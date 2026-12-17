# F64 matmul backward through unary input chains

This change admits existing native F64 `exp`, `log`, `sigmoid`, and `tanh` nodes,
interleaved with clones, on either matmul input. A pair of descending graph cursors
merges contributions before evaluating a shared unary ancestor. The existing
native unary VJP supplies the derivative; neither the runtime nor the native test
transport imports PyTorch.

The complete 2,845-function parent is pinned to
`454104bf3d053f63a24ebf3604c83a5ecfe63b0385398beb0d1afac8db7b05d5`.
`compose.py` replaces exactly `f64mmad2806_leaf_base`,
`f64mmad2806_preflight`, and `f64mmad2806_input_backward`. Two new operational
helpers and three preserved original aliases produce 2,850 functions. The whole
parent is recovered by the checked byte inverse; native call arities and the
complete call graph are checked before source output. The emitted HIA changes
are retained in `complete-delta.hepta`.

Every admitted unary input graph is checked for the correct saved Version and
freed state before backward writes any gradient. Forward use of a previously
consumed unary result remains possible. Unsupported input kinds still refuse.
Retained unary gradients receive an independent native copy of the incoming
contribution, including when a shared-input merge has already bumped that
contribution's Version. The first implementation failed this Version check on a
shared `exp` ancestor; the corrected implementation and failure record are both
retained in the development evidence.

## Actual build and finite observations

The actual cold build used the existing stack compiler and Image16 linker, with
all original portable build predicates. It compiled 55 units and linked the
native executable in 56 child processes without reused object files.

| Product | SHA256 |
| --- | --- |
| Complete HIA source, 9,482,881 bytes | `a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f` |
| Native ELF, 10,919,936 bytes | `7dbc97e4b25e662e47f610aded57f530eb73096d6cdea51cf312699627f13bfb` |
| Compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Image16 linker | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

The new 44-case test set contains 32 ordinary success cases, four permitted
unsaved-tensor mutations, four saved-Version failures, and four freed-input
failures. All 36 successful cases matched the fixed actual PyTorch process in
every observed logical/storage byte, shape, stride, storage offset, Version,
gradient identity, and retained-gradient property. The cases include ranks
2–4, empty inner dimensions and batch dimensions, both operand positions,
shared ancestors, mixed unary/clone chains, repeated backward, and held cleared
gradients. The eight refusal cases matched the intended failure status and
preserved the complete native Owner, including its mapping identity. Full native
lifetime checks passed after all handles were released. There were 4,288 actual
protocol frames and 8,576 complete Owner endpoints.

**The eight failures do not match all PyTorch error side effects.** The fixed
PyTorch reference publishes some retained intermediate/output gradients before
raising. The native public packet preserves its existing all-or-nothing Owner
contract. The complete actual pre-error and post-error PyTorch states are retained
as `pytorch_error_state_differences`; this remains an open public compatibility
item. A 44-case protocol-contract PASS is not a claim of 44-case full PyTorch
equivalence.

All 54 original clone-input matmul cases also passed using the unchanged original
`execute`, `expect`, and lifetime functions: 7,994 frames and 15,988 complete Owner
endpoints. That original independent integer oracle does not establish signed
zero or Version equality. Its qualification is reported separately.

The fixed reference is PyTorch `2.15.0+cpu`, source commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. All eleven original repository oracle
provenance predicates ran in the same process before the new reference cases.
The process used AVX2 and one Torch thread. Full PyTorch rewrite completion is
false; arbitrary input DAGs, nested matmul inputs, views, other dtypes, general
transcendental exactness, and the error-side-effect gap are not qualified here.

## Reproduce

Start with the exact complete parent source, a fresh output directory, and the
existing repository toolchain. These are the actual build stages:

```sh
python3 -I -S -B tools/current_runtime/f64_unary_input_matmul_ad_v1/compose.py \
  --parent /path/to/parent2845/aggregate.hepta --output /path/to/source2850

python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime /path/to/source2850/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name f64-unary-input-matmul2850-v2 --prefix hiaf64unary2850 \
  --output /path/to/partitions2850

python3 -I -S -B tools/current_runtime/linker_image16_v1/portable.py \
  --manifest /path/to/partitions2850/manifest.json \
  --source-root /path/to/partitions2850 \
  --compiler /path/to/stack-module-compiler \
  --linker /path/to/generator-session-linker-image16 \
  --output /path/to/native2850
```

The test commands and the distinction between successful equality and refusal
rollback are documented in `tests/f64_unary_input_matmul_v1/README.md`.

## Parallel source histories

The top-level `compose.py` and `complete-delta.hepta` implement the 2,850-function
successor described above. Its complete original source admission is preserved
in [source-admission2850.json](../../../reports/f64_unary_input_matmul_v1/source-admission2850.json).
The registered `typed_training2962` profile selects this top-level composer.

A concurrently published `source/compose.py` describes a distinct 2,846-function
source, SHA256 `7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252`.
Its original `source-admission.json`, `paired-report.json` and `actual/` records
remain at their existing paths. They describe that separate source history and
are not the source identity selected by the 2,962-function profile.
