# F64 matmul autograd over clone input DAGs

This source composes 2,845 native HIA functions from the entire unchanged 2,806-function parent. The eight changed original functions and all 39 added functions are preserved with complete byte inverses and complete call-arity and DAG checks.

The new input traversal accepts only original F64 leaves or descending clone-only chains ending in such leaves. Two cursors process graph nodes in reverse topological order, merge at their first shared node and accumulate each leaf and retained clone once. Retained clone gradients are real independent native copies; the identity VJP keeps the incoming contribution for propagation. General other operand graphs are still explicitly unsupported.

Two actual cold builds produced the same complete 172 products across 55 units. Exact source SHA256: 454104bf3d053f63a24ebf3604c83a5ecfe63b0385398beb0d1afac8db7b05d5. Exact ELF SHA256: 9d7f57b6b086d03b9de2dd44fd9af6b1b399c26f2f5f03b1874bfec847c8239e.

The new 54-case actual native suite passed all exact integer values, gradient clearing/accumulation, shared paths, retained intermediate gradients, public releases and full Owner lifetime checks: 7,994 frames and 15,988 complete Owner endpoints. The same fixture on image 2,842 refused all 54 cases; its full failure records remain intact. These are finite observations. The integer oracle does not specify signed zero; strict actual PyTorch version/storage/IEEE-bit comparison is separately required.

A new fixed PyTorch 54-case reference was launched with the complete original eleven provenance predicates, before/after private custody and the original reference lock. Its authoritative outcome is not claimed here. Independent replay and the full raw archive are separate gates. Prior image qualifications are not transferred. Full PyTorch rewrite completion remains false.
