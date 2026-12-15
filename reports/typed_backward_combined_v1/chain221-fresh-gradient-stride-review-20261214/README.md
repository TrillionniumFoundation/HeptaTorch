# Independent review of 221 fresh-gradient stride preservation

This is a source review of fixed commit `530f9279681ae9ef5af616e4b6fe8e861f213b3e`. It does not change any production source or frozen test and does not claim native 221 qualification.

The exact current aggregate is SHA-256 `3b58cab4fad1793e15bbd62815c35ec44884972f6656598db9e404fa7b910604` (6,475,044 bytes). The actual complete parent is `d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b` (6,403,212 bytes). Independent H job `1a278b6e494-10ced-1cbb3` rebuilt both the original and current 221 aggregates, checked both whole emitter outputs, inverted the entire current source to the exact parent and inverted the derived backward body to the exact corrected 220 function. The authoritative result is exit 0, complete durable stdout 3,870 bytes, zero stderr, no timeout. Its report is preserved byte for byte.

Only `tb221_backward` differs between the two 221 aggregates. The current aggregate retains all 2,040 untouched parent bodies, the same three shared gateways and all 23 other new function bodies. This is a count of source functions, not PyTorch operator coverage.

## Fresh geometry and Version reasoning

The new copy runs only when the leaf has no existing gradient binding. Its destination is the just-created VJP output. The output constructor allocates a new `64 + 16 * rank` geometry Hold, copies the leaf shape, and creates an independent data allocation and Version using `source=0`. Each `rankn_stride_base` resolves that tensor's own Hold. The new loop has exactly one store, directed to the fresh output's stride vector. Its reads come from the leaf's stride vector.

For admitted rank 5 through 64, the final store ends exactly at `geometry + 64 + 16 * rank`. A large singleton stride such as `INT64_MAX` is copied as an eight-byte value; it is not used as a memory displacement by the copy loop. The contiguous predicate requires canonical strides for axes of size greater than one. Singleton-axis stride changes do not change element addresses, so the existing contiguous accumulation remains valid.

The complete old first-publication suffix is unchanged: the original Version check and single bump run after the geometry copy, then retain and leaf binding run. No extra bump is needed for constructing this new gradient before its first external availability. Precisely, the lower-level constructor invokes `publish_tensor` internally; this review's publication boundary is the leaf gradient binding and command response, not that earlier internal allocator bookkeeping operation.

The original accumulation, clear, release and all original 220 functions remain unchanged. The earlier complete Hold272/collector review is retained in the adjacent `chain221-parent-release-review-20261214` directory.

See `semantic-findings.json` for the source basis of each conclusion. Complete relevant parent function bodies, read requests, SDK responses and unchanged-source checks are retained here. The full numerical, Owner, Version, last-edge reclamation and physical replay gates remain necessary on the exact new native image; this review does not replace them.
