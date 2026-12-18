# Complete checkout source for the F32 tanh VJP successor

Run from a complete checkout:

```sh
python3 -I -S -B tools/current_runtime/portable_training_f32_tanh_vjp_v1/compose.py --output build/portable-f32-tanh-vjp-source
```

The output directory must not exist. The producer first executes the original complete 825-input 3395-function reconstruction. It then executes the original FMA successor composer with exactly three recorded relocations/admission changes. `apply-inverse.json` restores every byte of that original composer.

The historical H source-proof identity is replaced by the actual checkout-produced parent report, its complete original inner join report, the unchanged 825 source inputs, and all four original phase requests, terminal records, and entire stdout/stderr streams. Original source, SSA, call ABI/DAG, parser, route, readonly, scalar FMA and eight whole-body corruption checks execute unchanged. Four additional corrupt parent-evidence controls must fail.

The HIA change remains the existing one-function tanh VJP replacement: compute the derivative with the already present integer F32 `fmaf(-y,y,1)`, then multiply the incoming gradient separately. No new HIA function or primitive is introduced. The expected aggregate is 11,117,679 bytes, SHA256 `b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9`.

This package produces source and complete process evidence. Native compilation and all consumer/numerical qualifications require separate actual executions on this exact successor. The full PyTorch rewrite remains open. Original 3000-second parent and 2400-second source-phase budgets are retained.
