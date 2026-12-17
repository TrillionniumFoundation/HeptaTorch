# F64 matmul with ordinary clone autograd

This increment extends the low-rank F64 matmul gradient runtime with ordinary public `clone` (opcode 18). The public argument guard previously rejected this operation before the clone implementation. A narrowly scoped F64 argument wrapper now admits the complete validated descriptor. Other arguments retain the entire original path.

The native clone allocates independent F64 storage, copies actual words, and records a clone graph edge. The original backward loop follows clone identity derivatives and preserves retained gradients. Clone edges do not require saved tensor bytes, so their preflight follows the parent even after saved-state release; matmul still enforces its own original saved-value lifetime and version checks. The complete descriptor validator and incoming-owner release census include these edges.

## Actual same-image evidence

Aggregate: 9,464,852 bytes, SHA-256 `c3e06d68c3e6622b010d370fb3e584ffb479e9b44e97af4db1bdde903494c02e`.
ELF: SHA-256 `da046f5cbf93a094c7b560013288537e1f1926e69540c07b32b624f128cfe309`.

Two independent cold builds produced 55 units and 172 identical complete products. On this image, all 48 original matmul AD cases passed (3,224 frames / 6,448 complete Owner endpoints). The additional 48 cases with two ordinary clone edges also passed (3,848 frames / 7,696 complete Owner endpoints). Both include repeated backward, retained gradients, clearing bindings while holding old gradients, shared operands, empty dimensions and early public input release.

The base 48-case diagnostic still matches all 7,350 fixed PyTorch fields. The actual fixed PyTorch clone-tail reference is running under the original environment lock at this checkpoint. Final clone-tail metadata qualification, independent replay and full physical archiving remain open. The preceding image's 48 clone rejections and the intermediate parent-pin report failure are preserved.

## Source and build

The complete 2,806-function parent is recovered by inverse composition. This source has 36 added functions and eight changed originals; 2,798 originals are unchanged. Function totals identify source composition and do not measure full PyTorch compatibility.

Use `build.py` with the frozen combined2806 aggregate and all project/compiler/linker inputs in `build-dependencies.json`. It executes both original cold builds and the complete product checks. High-rank and other operand-DAG matmul gradients remain separate work. Full PyTorch rewriting remains HOLD.
