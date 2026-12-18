# Integer Q60 tanh at the original F32 unary entry

This producer starts from the exact R141 sigmoid-forward source e309f30c727a6ac6a98862e6b6390f94ff9dd38a8d0c0ead5a731a048cafe50a. It replaces only tanhf with one call to the three complete, unchanged Q60 integer helpers introduced in f32_tanh_q60_3341_r140_v1. The original tanhf body and the complete source producer inverse are included. All other 3334 functions, including both R140/R141 sigmoid fixes, remain byte-identical.

The original coefficient recurrence, integer-width checks, closed call graph, SSA checks, external-call census and whole-parent inverse are preserved. This is a separate legacy opcode3 path from the rank-N F32 nonleaf integration. It has 3338 functions after adding the three identical helpers. The old/new parent and helpers are bound by complete bytes; no earlier numerical qualification is transferred.

Actual finite F32 forward and retained-backward comparisons are required for this image. The Q60 algorithm has no host arithmetic or expected tensor-word table. The default manifest, public dispatcher, Saved lifetime, retained gradients, Owner and ordinary/partial backward policy are unchanged.
