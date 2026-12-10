# PReLU ABI correction on the complete 1102 source

**Status: complete source, original-parser and actual-HIA model checks passed. Native execution remains pending on the final combined candidate.**

The original 1102 cold attempt stopped in the unchanged generic source parser: the coalesce block of native_prelu_forward_phase had 18 parameters while the frozen ABI allows 16. Its complete 308-source-control / 616-refusal gate had passed first, but compiler, linker and PReLU native execution did not begin. That failure remains a failure and is retained in full.

## Exact correction

The corrected coalesce edge carries 16 values. The block reads rank from the same output descriptor and recomputes the packed axis order from the unchanged output/input stride descriptors using native_gradient_mul_axis_order. It adds no Owner fields, cached state, allocation or Storage writes. The complete function-body inverse recovers the original bytes. All other 1101 functions remain byte-identical; no functions or external call targets were added.

| Identity | SHA256 |
| --- | --- |
| Corrected complete HIA | `a1da44ca7c645e50781f2424eb5bda6edd220d931bac95701ef69635f5d3b4fb` |
| Corrected project | `609180441d2668ff8ab9a13eefc5ba33b5c158568eed2effab5246d36f6ab91f` |
| Corrected source contract | `11b582cc56a3d34b357bccce9f658e14d74a4f9be438ba89503529d4bc13cd18` |
| Original failed 1102 source | `f03ac441d2adc99a2ff21f32dc6c095ea540997165ce7aaf495e19dc176a0777` |
| Original phase body | `2b9f201b5657c970c95962aae1edfed10d0af69c305df7ffa12ee986715e923a` |
| Corrected phase body | `25ae74e67387f9d12983658d9cfbf419c0cfad098f36c60fca47ee7a107f3258` |

## Actual completed checks

| Check | Result and boundary |
| --- | --- |
| Frozen generic parser and physical partition | Complete 1102-function aggregate accepted under the unchanged 16-parameter limit; an actual 17-parameter damaged block was refused |
| Original HIA arithmetic model | 1176 rows and 62,916 word comparisons passed |
| Original HIA phase model | 360 cases and 18,960 word comparisons passed |
| Original HIA backward/layout model | 126 cases, 1206 gradient-word comparisons and 126 layout comparisons passed |
| Full original800 source inverse | All 782 physically bound source files passed, with complete before/after input checks |
| Corrected-source admission | 215 changed-source variants and 430 production refusals passed |

Only model input identity bindings changed; full-file inverses retain the original comparison functions and interpreter. Model passes do not validate a compiled PReLU allocator or native transaction. The corrected layer did not run another independent cold build. The inherited111 suite is still required exactly once for the final combined source and cannot be borrowed from the failed predecessor.

## Preserved evidence

[Complete source and model evidence](evidence/abi-source-v1/README.md) preserves the original first preflight failure, the original source-only successor, the complete failed cold attempt, the corrected preflight/models, the complete corrected source seal and admission controls. All four published source/evidence directories are represented by a complete archive member manifest. Paths and external reference/tool identities remain those of the recorded executions; an explicit validated binding is required for a different execution layout.

The old first preflight also failed while lifting an existing invalid source envelope named incorrect_runtime. That source-control wrapper correction did not change the 1102 HIA bytes. The later 18-parameter failure is a distinct defect, fixed by this module.

The final planned PReLU/nan_to_num combination must obtain its own complete cold-build and native/reference qualifications. These bounded checks do not establish full PyTorch replacement.
