# Low-rank F32 chained-matmul investigation

This separate diagnostic reads the complete fixed double3395 source and its actual native image without executing native code or Torch. It keeps the original full function parser module and records the complete public matmul/argument closure, every function identity/callee list, and selected backward/lifetime functions.

The rank5/rank64 double16 gate remains unchanged. The current extra double admission still has a rank>4 predicate; that fact alone does not establish a low-rank defect. The repository also contains one historical current800 rank2 matmul/ReLU/matmul training fixture. Its old-image result does not establish current rank2/3/4 behavior.

The next stage will preserve complete current numerical/Owner observers while fixing an independent literal low-rank population and its corresponding actual fixed-Torch reference. No runtime qualification is claimed by this source audit.
