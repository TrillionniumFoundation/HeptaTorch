# Public 147 observation of plain F32 graph operands

This HIA component fixes a concrete query failure for a live plain F32 operand held by a rank-N matmul graph. It adds `rankngraph147_query_lookup` and changes one call in the complete `rankn_command` body. The exact candidate has 3,392 functions, 11,120,421 bytes and SHA-256 `6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f`.

## Reproduced failure

The original non-retaining case 7 completed two backwards and all expected gradient comparisons on source 3390. Its final public 147 method-2 query of input b returned error 9. The full failed trajectory remains immutable. Compared with the earlier successful input query, all 84 descriptor words except incoming references at offset 208 were unchanged; that count changed from zero to one. Tensor, Storage, Version, geometry and every data byte stayed equal.

The original graph-parent census identifies exactly one edge from live matmul node 5 to b. The existing complete geometry, basic, plain and incoming-reference validators all accept the object. On the same complete 699,024-byte committed Owner, public 202 methods 2 and 3 return the entire expected metadata and logical data, and public 53 succeeds without changing a byte. The old public 147 route rejects it because `rankn_views_metadata_valid` requires offset 208 to equal the view-retention count at offset 600. Here those values are one and zero. The published source 3391 shared-gradient repair still rejects this separate case because its selector requires more than one private gradient binding at offset 400; b has zero.

## Bounded HIA change

The new wrapper considers only public 147 query/read methods 2 and 3. It requires rank greater than four, dtype F32, zero private gradient bindings, and positive incoming references. It then calls the unchanged full `ranknmmad3128_plain` and `stridedchain2414_incoming_valid` functions. The latter independently counts all original graph-parent edges and requires their total to equal the stored incoming count. A qualifying node is returned to the original query/read implementation.

Every other path calls the exact published `ranknshared147_query_lookup` helper, which remains present and byte-identical. The wrapper does not change the view validator, allocator, mutation implementations, training admission, gradient kernels or any other existing function body. The existing `rankn_command` signature and every original call except this single lookup remain unchanged. Requires-grad objects, own-gradient metadata, unknown geometry and inconsistent graph-reference counts receive no new exception. Low-rank and other-dtype objects retain their original routes.

## Evidence completed at this source publication

The complete parent 3391 and candidate 3392 were reconstructed from fixed inputs. Both full-source inverses, all 3,390 untouched function bodies and signatures, the complete 3,392-function structure and call DAG, and typed SSA for the two changed or added functions passed. The new helper has seven blocks and uses only the original callees. The external dependency set and native budgets are unchanged.

The fixed source-model controls actually executed 44 direct helper comparisons: four observations of the real b/c operand states were newly admitted, and 40 comparisons preserved the complete original return value and all Owner bytes. The latter include real handles and explicitly labelled synthetic field mutations; they are not all refusal cases or valid reachable states. A wrong positive incoming count reaches the original census and is refused. Seventeen full public entry executions cover repaired b/c query and read, unchanged copy/release and required-leaf refusals, the original seed route, the previously repaired shared-gradient query/read route, and a complete Owner audit. Successful repaired reads leave every Owner byte unchanged; public differential controls also compare complete trial bytes and complete reply bytes.

These checks reuse two fully recorded actual committed snapshots. They do not replay their setup. The fresh case-7 run on source 3392 and subsequent cases are separate evidence increments. Cases 0–6 remain source-3390 results; this component does not relabel them or claim all 17 cases passed on source 3392. Python composition, native execution and a PyTorch comparison have not been performed by this component's author. Qualification remains HOLD.

## Reproduction and source boundaries

`contract.json` pins both HIA files, all six original source inputs, the complete parent/candidate identities, the original failure and the full source/control programs and results. `source-v1/index.json` records the exact one-call edit and evidence locations. The complete candidate is the fixed 3391 source with that whole command replaced and the new helper appended without separators. Replacing the command back and removing exactly the appended helper reconstructs the entire 3391 input byte for byte.

The repository's separately reviewed Python composer, partitioner and CI entry may be published alongside these files. This five-file component does not introduce another compiler, change a budget, or execute a historical source as current.
