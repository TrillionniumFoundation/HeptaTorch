# Independent CPU I64 nonzero159 draft

This source is an uninstalled implementation draft over the exact complete 1445 parent. Neither the original parser/SSA/partition, compiler, fixed Torch reference, nor native candidate has run for this draft. The seven HIA bodies have a complete whole-parent byte inverse. The separate 158 candidate is read only to audit dispatch availability; its operation is not merged into this candidate.

## Declared finite implementation scope

The proposed wire is eight unsigned protocol words: [159, 1, 1, input_handle, 0, 0, 0, 0]. It accepts a live CPU I64 no-AD input with rank at most 64 and returns one independently owned I64 coordinate tensor. The output shape is [nnz, input_rank]. A scalar nonzero input has one empty coordinate row; a scalar zero input has zero rows. Counting and filling use the original checked logical load path, including every storage and offset check. There is no host-side numerical implementation or zero shortcut that bypasses checked reads.

The fixed official nonzero_out_cpu implementation explicitly requests strides [1, nnz]. This draft installs that geometry and stores through rankn_i64_default_store, which resolves the real output strides. Actual shape, strides, byte storage offset, initial Version, empty-result identity, and all seventeen snapshot fields still require the independent frozen oracle. No result from count_nonzero158 or any parent candidate is a qualification for this draft.

Protocol format or unsupported dtype/AD is status 7; invalid handles use the original status 1; the inherited element cap uses status 2; allocation failure retains the original status 3 and whole transaction behavior. Corrupt geometry remains rejected through the original runtime paths. The normal publication and release machinery is unchanged.

## Complete source provenance

project.py binds the complete parent1445 aggregate, all parent local inputs, its exact project and contract, and executes its original whole-source verifier on the recovered parent. The current command is replaced in full, the previous command is retained under one complete renamed body, and six new complete bodies are appended without inserting interfunction whitespace. The inverse removes that exact suffix and replaces the single full command body, recovering every parent byte. All other 1,444 parent functions are unchanged.

Whole source bytes and proposed function population are identity facts only. No expected unit count, native qualification, full800 result, or upstream API completeness is inferred from them. The source proof separately identifies the literal 159 inside the complete numerical seed-table body, avoiding a false opcode conflict.

## Reference and unresolved host identities

The new reference source preparation is a separate operation. Its first launch and one expressly authorized same-key reconciliation returned MCP timeouts without a job ID. Its exact request remains preserved under key runtime-validation-fixed-nonzero159-reference-source-v1. The earlier immutable C-file materialization request also remains historically unknown. Do not replay either operation, change a key, or infer nonexecution from absent output files. Torch is not authorized until the complete reference SOURCE result and exact request receive root review.
