# Native signed Int32 default-layout binary arithmetic

This source package extends opcode **150**, version **1**, actions **1 add**, **2 subtract**, and **3 multiply** with a private signed Int32 implementation. Both inputs must have dtype ID 7 and use the existing no-gradient view policy. The complete receiving program is the 2371-function nested, logical, Int32 factory, triangular-forward and unary source. Appending four functions and changing one tensor call produces 2375 functions.

## Native implementation

The new dispatcher reads the left input dtype. Int32 inputs enter the private path; every other dtype reaches the entire existing Int64 implementation. The old command retains its version, action, reserved-byte, handle-lookup, result-publication, error and response logic. Its only edit is the tensor callee. The earlier canonical-C binary opcode149 is unchanged.

The complete original Int64 default-layout count, broadcast-shape and checked-offset algorithms remain in use. All shape entries, strides, handles, offsets and descriptor fields retain their 64-bit representation. Only element loads, stores and storage capacity use four-byte words. Addition, subtraction and multiplication explicitly mask every result to the low32 bits. Thus negative operands and integer overflow follow signed32 modular arithmetic, including INT_MIN and the largest positive value.

The existing four-byte available, store and layout functions have historical F32 names. They operate on raw bytes and geometry; no floating-point arithmetic occurs in those helper bodies. Their entire original Int64 derivations are verified and preserved. Output descriptors use the existing private Int32 constructor. Inputs use the whole prior Int32 unary admission function, including its complete private-view policy.

## Complete source verification

`source-edits.json` records all four complete original source files, exact counted edits and whole-result identities. Reversing every recorded substitution must reproduce every original byte. The three new computation bodies derive from the originals; the fourth function is a fully identified dtype dispatcher.

`patch.py` first verifies the complete pinned unary source package and all of its dependencies. Static admission parses all four new functions and the full public command, checks SSA and function signatures, and requires the whole existing constructor and three raw-width helper derivations. Seven deliberately changed source inputs must fail: truncated function, duplicate function, unparsed suffix, duplicate SSA, wrong block arity, wrong integer mask and wrong load width. The seven prior unary controls remain required.

Applying the patch requires the complete2371 source, all33 fixed helper identities, all five prior unary bodies and its changed public command. It verifies every function of the resulting2375 program, the complete call graph and each receiving dependency body. Removing the four appended bodies and reversing the one public-command edit must recover the entire2371 input. All2370 other parent functions remain byte-identical, and external runtime dependencies remain unchanged.

The caller must reconstruct the complete parent using its existing source chain. This patch does not independently reconstruct that parent and does not accept a function count as a substitute for caller-side reconstruction.

## Validation scope

The root source review parsed all five affected HIA functions and39 blocks. It interpreted the actual HIA arithmetic body for8516 operand pairs and25548 operations against independent signed32 BigInt arithmetic, including boundaries and deterministic varied words. That check is a source-level arithmetic check; it is not native execution or a Torch comparison.

The source workflow executes complete Python source admission and all refusal controls. Native cold construction, fresh Torch numerical matrices, real allocation-failure recovery and the original Int64 regression remain separate required gates. No runtime qualification is claimed by this source package. Mixed dtype promotion, alpha, out/in-place arithmetic and gradients are outside this package's implemented input domain. The repository's full PyTorch rewrite remains incomplete.
