# Native CPU F32 PReLU source

This layer implements the out-of-place CPU F32 PReLU forward operation and both first-order gradients in HIA. It adds 19 functions, including two complete inherited entry aliases, and changes six integration functions. The frozen standalone projection contains 1082 HIA functions. It derives from the actual 1063-function source; this function count is not a count of fully implemented PyTorch declarations.

## Implemented behavior

Command 3, selector 65556, accepts the input public handle and a weight public handle at packet offset 24. The autograd operation is 77. Within the inherited rank 0–4 and resource limits, a single weight is shared across all elements; a one-dimensional weight with multiple elements is indexed by input dimension 1. Scalar, empty, strided, offset and broadcast inputs retain the corresponding bounded interface checks. Invalid weight shapes and unsupported dtypes use the existing error and transaction machinery.

Both operands refresh their view histories before allocating the result. The output uses the inherited `empty_like` layout rule. Any differentiable result saves both input and weight version identities, including an operand whose own gradient is not requested. Backward sends the two contributions through separate incoming edges, preserving the case in which both arguments name the same tensor. Input-gradient layout follows the actual input/seed iteration order. Weight gradients reduce the expanded derivative in the fixed AVX2, single-thread reference order, including vector prefixes, scalar tails and four-level accumulation. The implementation does not allocate a simulated tensor descriptor to perform that reduction.

Forward and elementwise backward handle F32 signed zero, infinity, subnormal values and the observed operand-dependent NaN behavior. The supplemental reduction comparison treats NaNs by class and compares all non-NaN words exactly; it does not claim a portable NaN payload contract for reductions.

## Frozen source identities

| Input | SHA256 |
| --- | --- |
| Parent source, 1063 functions | `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14` |
| Candidate source, 1082 functions | `5ad6d4dea63ee9176f7565310bc1e21e673833448510d07842a7b6b094013a67` |
| Source projection | `f96b924257c4b8fd6d93958138330874b0dc7c8d7588a4ccd03bff8d580f3419` |
| Source contract | `6b5c39592db95d271687f9d66faeaff08f0e717b38b9de636c873feb1f726d6d` |

The source sealer read 711 complete inputs and restored the candidate through every inherited layer to the exact original 800-function source. The standalone job exited successfully, with complete stdout and stderr receipts. Its source controls rejected all 54 damaged complete candidates through both production readers, for 108 refusals, and checked 253 call interfaces in the added and changed bodies.

## Executed observations and their limits

These results concern source validation or interpretation, not an executable PReLU qualification:

- The final HIA word/phase interpretation matched 1176 fixed-reference arithmetic rows and 62916 word comparisons.
- The final three-operand phase interpretation matched 360 layout/weight cases and 18960 forward words.
- Actual HIA backward and layout interpretation matched 126 reference cases, 1206 gradient words and 126 layouts.
- Both the independent reduction model and the actual HIA reduction/layout interpretation matched 153 additional cancellation, vector-prefix, cascade-boundary and mixed-layout observations, including 2603 weight-gradient words and 153 layouts. Their complete transcripts and result records are separate.
- The actual HIA backward/layout interpretation matched 256 additional scalar, unit-reduction and empty cases, including 752 gradient words and 256 layouts. All gradient words in this check, including the sign of zero, were compared exactly.

The evidence retains the initial 192 forward NaN-priority mismatches and the failed attempt to reuse the previous reduction family, which produced six one-ULP differences. Neither failed approach is the sealed final kernel. The first failure led to explicit three-operand phase selection; the second led to the new physical-iteration reduction path derived from the fixed primary SumKernel source.

No standalone PReLU cold build or native numerical qualification is claimed by this directory. The subsequent integrated projection must compile its own exact source twice, execute its own PReLU matrix, lifecycle and resource checks, and perform independent physical readback of that same executable's evidence. Existing 1063 results do not transfer. Full PyTorch declaration, derivative and system closure remains open.

## Source and reference roles

The seven `.hepta` files are native application source. `project.py`, `seal.py`, `source_controls.py`, the complete build-driver derivation and the reduction derivation validate and assemble those files. Python is used for build orchestration and independent validation; the numerical implementation is in HIA. Reference-only probes use the fixed CPU Torch build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one thread. The upstream implementation study is pinned to `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.
