# Alias-free source components for the cold-build profile

`source_partition.py` applies the unchanged original dense partitioner and
parser to the exact E48 source. Its two explicit identity/size edits relative
to the BF wrapper are recorded in `partition-derivation.json`; all original
budgets, support modules and complete reconstruction predicates remain active.

The actual source-only run reconstructed all 3,485 complete function bodies
exactly once across 30 modules, using prefix `hiafactory3485noalias`.
`source_interpreter.py` is the unchanged whole-plan selector for the exact
CPython 3.12.16 executable. These components do not admit cold builds by
themselves. The full cold consumer must validate both independent builds,
their original plans and their complete physical identities.
