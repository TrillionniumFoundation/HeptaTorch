# Five active axes: independent source candidate 2912

This branch contains a concrete HIA emitter and a source-generation gate. The frozen runtime remains actual2904. The new emitter, source composer, build adapter and four-session fixture have been written; Python emission, whole-source reconstruction and the source controls are still pending the independent CI run. No new Torch or native result is claimed.

The draft composer deliberately contains three `PENDING` identity values. The source-only CI copies it to a fresh producer directory, runs the exact emitter, reconstructs the proposed source independently, and freezes only the kernel SHA256, source SHA256 and source byte count. It records and verifies the complete inverse of those three literal substitutions. The frozen composer must then regenerate every kernel byte, reconstruct all of actual2904 and its actual2895 ancestor, verify every HIA function and the complete call graph, and reproduce every admission field. The original draft and all inputs remain unchanged. Native work must use the resulting frozen identity and an independently completed cold build.

## Implemented domain

The additional route is limited to Half and BF16 leaves with rank at most64, positive element count at most262144, exactly five nonsingleton axes with positive strides, positive sizes, and a complete span inside the already admitted Storage. The old predicates run first. Empty leaves, earlier injective layouts, the prior two-, three- and four-axis routes, all original arithmetic and Version behavior, and the original Owner/transaction machinery retain their complete old bodies.

For example, shape `(2,2,2,2,2)`, stride `(2,3,4,8,16)`, offset1 and38 physical elements gives32 distinct logical addresses and relative span33. The new fixture preserves the entire earlier four-axis observation loop: both dtypes, identity and direct-view paths, two retained clones, three backwards, clear/reaccumulate, every physical leaf and seed canary, gradient layout/Version, held objects and all eight object tables at release. Only the population body, description and report labels change. It has not yet been run against Torch or HIA.

## Exact injectivity and inverse mapping

All extent/stride/output-weight triples move together through a fixed insertion sorting network. The two largest extents form the modular pair; the three smallest extents `k,l,h` are the planes. The original complete pair-collision and pair-decoder HIA bodies are reused without modification.

The collision loop covers one representative of every nonzero signed plane-difference pair:

- `dy=0, dj=0, dz>0`.
- `dy=0, dj>0`, with both signs of `dz`.
- `dy>0`, with both signs of `dj` and `dz`.

The unchanged pair solver receives `a*(m-1)+b*(n-1)+abs(c*dz+d*dj+e*dy)`. A zero plane sum must still be checked. Each unsigned subtraction in the absolute value follows its explicit ordering branch.

For sorted extents, `P=k*l*h` satisfies `P^5 <= count^3 <= 2^54`. The implementation's bound2048 therefore preserves the whole count-bounded five-axis domain. Its difference loop performs fewer than8192 pair checks; a decoder performs at most2048 plane checks. These are source-level work bounds, not measured native performance.

The root agent's independent mathematical model is published at commit `f200423630b257b2418c287603060cd6a94a17e8`, under `reports/five_axis_bounded_geometry_v1/`. It exhaustively compared537824 small layouts and all840 feasible three-smallest-extent tuples. Its observed exact maxima were1728 planes and6083 half-difference vectors. That model is independent supporting mathematics, not a new native qualification.

## Exact160-byte plan

The marker is68. There are exactly20 u64 words and one160-byte allocation:

| Byte offset | Value |
| ---: | --- |
| 0 | marker68 |
| 8,16 | pair stride a, extent m |
| 24,32 | pair stride b, extent n |
| 40,48 | plane stride c, extent k |
| 56,64 | plane stride d, extent l |
| 72,80 | plane stride e, extent h |
| 88 | u + v*2^18 + w*2^36 |
| 96 | t + q*2^18 |
| 104,112,120 | gcd, modulus, inverse |
| 128,136 | available elements, logical count |
| 144,152 | reserved zero words |

Every output weight is positive and strictly below the admitted count, so18 bits suffice. The first packed word is below2^54 and the second below2^36. Pair orientation swaps both the pair geometry and its output weights before repacking. The new decoder bounds both packed words, unpacks all five weights, checks the complete count/span/pair relations, and uses the unchanged pair decoder before adding the three plane contributions. It rejects holes with0 and returns logical destination+1 on success.

The allocation size, all20 writes and the decoder agree on this layout. Geometry and decoder helpers do not allocate or write Owner data. The existing caller still saves the plan Hold before later stages and releases that exact Hold on success. Failed allocations or later failures retain the original host shadow-transaction requirement. A zero-point decoder probe is not claimed to validate an arbitrary corrupted private plan.

## Source gate and remaining gates

The independent source CI restores the fixed public2849 capsule, runs all complete source composers through2904 without running a compiler or ELF, executes the new emitter, freezes the three candidate identity constants, and verifies the entire2912 source.

The additional source-control interpreter runs the actual emitted integer HIA functions and unchanged pure pair helpers. Its descriptor getters and160-byte allocation are explicitly synthetic contracts. It checks both ordinary and count-bound layouts, the packed131072 weight, rank64, holes, allocation failure and domain rejection. Three deliberately damaged source variants test the zero-plane sum, the negative middle-plane range and17-bit packing. Those controls are not real Owner or host-transaction tests.

Complete success or failure originals are always uploaded. The original876 job50126712442, the completed durable cold52668, and UNKNOWN19713/83086 remain independent. Required later gates include a fresh exact cold/binder, the four new fixed-Torch cases, and the complete original numerical/Version/Storage/Owner populations on the same new ELF.
