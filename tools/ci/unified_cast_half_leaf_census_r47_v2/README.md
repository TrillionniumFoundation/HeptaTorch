# Typed half leaf census CI: canonical reader repair

This immutable v2 package repairs one integration assertion in CI16. The source materializer writes the complete HIA spec with sorted JSON keys; the original reader compared that copy with the differently ordered original file. The corrected reader compares it with the exact canonical encoding of the parsed original spec. All other validation predicates and all sixteen source commands, populations, resource limits and source package bytes remain unchanged.

The original GitHub run [52177657811](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52177657811) remains failed. Its source command exited successfully; the coordinator rejected the spec serialization. The complete original and corrected runner bodies and the single replacement are recorded in CANONICAL_READER_INVERSE.json. The v1 package and workflow remain unchanged.

A records-only replay of the actual failed artifact reproduced the old rejection and passed all subsequent census validation using the corrected reader. It read 243 logical file bindings, replayed all 110 inverse files and the unchanged 28 clients, checked all 4453 function interfaces, and verified the original 191 model controls with 174 expected rejections. This replay did not execute source generation, a compiler, a native image, Torch, or a new GitHub job. It does not relabel the original failure.

The separate manual v2 workflow runs the unchanged original fifteen-stage pipeline and the original census source command with its original 180-second, 2-GiB stage ceiling. The job ceiling remains 60 minutes and the summed stage budgets remain 3180 seconds. CI17 v2 can use this package as its frozen parent. A fresh GitHub run must pass before the new CI execution is qualified.
