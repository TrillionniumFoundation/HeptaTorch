# Native integral cumsum and cumprod on one axis

This is a new implementation layered on the new recovered command132 projection. The original command136 source is unavailable; this implementation has distinct source hashes and requires fresh native execution.

Command136 is eight u64 words:

```
[136, token, signed_dim, mode_0_cumsum_or_1_cumprod, 0, 0, 0, 0]
```

Bool and I64 inputs produce a fresh detached I64 tensor with the original shape. Arithmetic wraps modulo2^64. Negative axes and scalar dimensions0 and-1 are supported. Empty axes and empty output shapes succeed with a fresh owner. Each prefix is written into its original logical location, using checked address/store helpers. Positive and zero strides, offsets and overlapping input layouts use the shared logical read traversal.

The shared kernel admits only modes0 through6. Modes3 and4 alone select argmin/argmax behavior and remain I64-only. Modes5 and6 alone select cumsum/cumprod behavior, accept Bool, preserve shape and write prefixes. The zero-width division guard avoids evaluating a zero divisor; a zero-numel output is completed before any row indexing.

project.py retains the standard project(parent_bytes) and source_pin_report(parent_bytes, projected_bytes) interfaces. The SHA-pinned common driver checks the exact parent132 wrapper, the exact shared kernel predecessor, every literal transition anchor, the inverse reconstruction, the final kernel hash and unchanged unrelated functions. The entry route adds only exact opcode136; reserved134/135/137 are unaffected.

Initial source status: SOURCE_CONSTRUCTED_NATIVE_NOT_RERUN. Any native PASS must come from new execution against this source and the unchanged locked oracle.
