# F64 same-shape division with one or two differentiable leaves

The existing 41f7/262a image rejects four original public scalar/vector input cases with exactly one requires_grad flag. The frozen public probe completed with exit 0 and full raw replay: 4 refusals, 116 frames and 332 complete Owner reads. That observation is preserved separately; earlier div48 qualification remains bound to its original image.

This candidate extends only division's gradient domain. The original add/subtract/multiply domain remains unchanged. The implementation supports the same fully admitted F64 direct leaves, equal shape, rank at most 4 and at most 256 elements, with either or both operands requiring gradients.

Four complete functions change: binary routing, binary-node admission, Saved validation and backward dispatch. One helper is added by exact whole-function derivation from the original constant admission. Its only edits are its name, rank==0 to rank<=4, and numel==1 to numel<=256. All original no-grad, history, binding, geometry and live-object conditions remain.

Cached gradient flags must equal the flags on both admitted parent descriptors. Division saves the left operand only when the right gradient is needed, and always saves the right operand when either gradient is needed. The backward implementation computes grad/right for a requested left gradient and (-grad)*((left/right)/right) for a requested right gradient, preserving the fixed Torch source's operation order. Unrequested derivatives are not computed or accumulated. Existing arithmetic, computed-leaf accumulation, retained gradient, Saved release and Version implementations are unchanged.

The complete 3,400-function source passed the original per-function SSA and slot checks, whole call ABI/DAG check and strict standalone parser. It has 37,118 blocks and 157,269 instructions. The entire 11,141,987-byte parent is recovered exactly by the recorded inverse; 3,395 original functions are byte-identical. All 18 complete source inputs were read again.

The new complete source is 11,152,676 bytes, SHA256 fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4. Complete source bytes, every function's provenance and full original/effective replacement bodies are archived. Source admission executed no native process, compiler, Torch or network operation.

Paired fixed-toolchain cold builds and actual new-image fixed-reference differential cases remain required. This source checkpoint does not transfer prior numeric qualification, change the default runtime, or establish completion of the full PyTorch rewrite.
