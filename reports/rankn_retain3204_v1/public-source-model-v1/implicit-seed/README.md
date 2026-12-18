# Complete implicit-seed retained-gradient source cases

The F32 and F64 scalar rank-five cases execute the entire fixed 3215-function HIA source through the unchanged source engine and original public session. Every backward request supplies seed handle zero. The actual `ranknretain_v1_copy_seed.one_word` branch executes for both dtypes. The independently computed unit-seed derivatives are compared with every captured tensor.

The cases cover retained first backward, a second backward that frees the graph, fresh nonleaf gradient accumulation, clear-binding behavior, retained gradient survival after parent release, all public releases, and exact Owner preservation when the freed graph is used again (status 7). F32 also holds the first nonleaf gradient throughout the second backward; F64 leaves that earlier gradient privately owned.

Both reports preserve all public requests and responses, every original entry attempt, complete reconstructible Owner states, captured tensors and code coverage. The final original Owner reader finds no live public tensor nodes; allocator backing storage is not claimed to be empty.

These are executions of source 10471982 bytes / `71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5`. They do not qualify the newer current3390 source or a native binary. The earlier interrupted F64 attempt is not counted. Native execution remains an independent gate.
