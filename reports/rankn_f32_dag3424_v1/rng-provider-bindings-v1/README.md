# Exact module and actual source-model provider bindings

The full aggregate and rng03 module have six overlapping private names. Module-qualified identities remain distinct; four overlapping bodies differ. The scoped 1270-function execution selected only the two call-free rng03 exports round_f16 and round_bf16; the other1268 scoped providers bind to the whole aggregate. The full3424 source-model executor loads only the aggregate definitions, and the tested F32/F64 paths execute no missing external RNG or half-precision providers.

Root reproduced the entire independent code-and-existing-coverage review. These finite provider bindings support the recorded cases. They do not establish general equivalence of globally coalescing all private module names, or execute additional RNG/half-precision cases. Coverage rows are distinct call sites, not counts of dynamic invocations.
