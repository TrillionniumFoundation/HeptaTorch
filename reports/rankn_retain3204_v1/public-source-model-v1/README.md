# Four complete retained-gradient public source cases

The full historical candidate contains 3215 HIA functions: 10471982 bytes, SHA-256 `71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5`. All four finite public-command trajectories passed against this complete received source. These are hosted HIA source-model executions; native compilation and execution, external PyTorch comparison, and current3379 integration remain separate gates.

| Case | Population | Public commands | Original entry attempts | Complete states |
|---:|---|---:|---:|---:|
| 0 | historical3204-f32-retained-nonleaf | 97 | 98 | 43 |
| 1 | historical3204-f64-retained-nonleaf | 86 | 87 | 39 |
| 2 | historical3204-f32-shared-leaf-retained-nonleaf | 74 | 75 | 31 |
| 3 | historical3204-f32-empty-retained-nonleaf | 86 | 87 | 39 |

Every report preserves the complete public request/reply bytes, all original entry attempts including the discarded allocation retry, complete Owner states as lossless deltas from the complete original initialization, tensor observations, and final original Owner validation. In total there are 343 public commands, 347 original entry attempts, and 152 complete states. The final check confirms that no public tensor nodes remain; the original internal page backing is preserved.

F32 and the shared-leaf case keep the first retained gradient externally held. Repeated backward produces a fresh retained gradient while preserving the held first object's value and Version. F64 and the empty case drop the first public reference, leaving the private gradient binding; repeated backward replaces that binding, and original outer command cleanup reclaims the old gradient. Leaf gradients retain the original in-place accumulation behavior. All cases check clearing, the persistent retain flag, a current held gradient surviving parent release, stale handles, whole-state refusal atomicity for backward after freeing, and final reference cleanup. The F32 case additionally checks the wrong-shape seed refusal. These four cases use explicit seeds.

The earlier F64 case is retained as a failure record. Its first gradient was fully captured, but public query147 rejected an F64 tensor carrying a private gradient reference. The separate same-state diagnosis executed existing query202 and read202 successfully, with complete descriptor/value agreement and no Owner mutation. The corrected runner selects this existing route only for the bound F64 case. No HIA source was changed for the runner fix. Case0 retains its actual original-runner provenance; cases1–3 were executed with the corrected runner.

The twelve source-refusal controls independently reject wrong/partial parents, extra source files, unbound changed bytes, a future profile, wrong edit coordinates, an extra separator, omitted/reordered helpers, an increased compiler budget, an unknown derivation field, and a changed candidate identity. The initial comparison treated JSON object insertion order as meaningful. The recorded replay uses object keys without order and keeps array order; every complete refusal output matches.

The index binds each complete report and the exact runner. Global qualification remains **HOLD**. No whole-PyTorch coverage, current3379 execution, native result, or external PyTorch result is inferred from these finite source-model cases.
