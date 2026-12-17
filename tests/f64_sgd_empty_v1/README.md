# Empty-gradient F64 SGD

This independent fixed population has 40 non-trainable direct-leaf cases and 8 existing requires-grad leaf controls, with 3 actual SGD steps per case. All gradients remain absent. Ten physical geometries cover rank0 through4, offsets, gaps, transposes, zero sizes, overlapping addresses and zero strides. Learning rates are the literal F32 +0, -0, 0.125 and1. Physical inputs include signed zeros, finite/subnormal values, infinity, quiet NaNs and signaling NaNs.

Expected values, identities, geometry, Versions, gradient absence and alias survival are observed from the fixed Torch environment. No expected arithmetic is computed by this producer. The full original reference lifecycle, shared nonblocking strict-oracle lock, original600-second collector, full before/after P8 member reads and unchanged resource/process predicates are preserved through executable whole-source inverses. This source increment has not yet qualified a native runtime.
