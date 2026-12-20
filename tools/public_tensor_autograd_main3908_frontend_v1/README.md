# Native Tensor and first-order Autograd on main3908

The explicit main3908 Tensor API includes tensor.neg(), -tensor, tensor.abs() and abs(tensor). The methods use the existing native F32 operators. Python manages the session, Tensor handles and public API; the original HIA service calculates forward values and gradients.

With the qualified dtype package and this source package installed, an existing Runtime can be used as follows:

    x = runtime.tensor([-2.0, 1.0], requires_grad=True)
    magnitude = abs(x)
    equivalent = x.abs()
    loss = magnitude.sum()
    loss.backward()
    gradient = x.grad
    x.grad = None
    # gradient remains an independently owned Tensor until it is closed.
    gradient.close()
    loss.close()
    equivalent.close()
    magnitude.close()
    x.close()

The finite absolute-value domain is CPU F32, ranks zero through four, contiguous storage at offset zero and ordinary first-order gradients. The native unary request is public3/operation26. Its tracked graph record is kind54. All actual input, output and gradient bytes retain their binary32 zero signs. The source fixtures include both zero signs and positive, negative and zero upstream gradients; the new native and Torch outcomes are pending. Nonfinite values and higher-order derivatives are outside this added qualification scope.

Every one of the 67 existing Tensor and Runtime methods remains byte-identical. Including NativeError.__init__, all 68 pre-existing class methods are retained, and the three abs methods bring the class-method total to 71. The additions reuse the original lock, live-handle and Owner checks, handle adoption, metadata and release paths. A metadata failure releases the newly adopted result and preserves the primary exception if cleanup also fails. Gradient caches, public91 publication, public92 clearing, the request journal and final Owner closure keep their original implementation.

Absolute value does not widen matmul-operand or retain_grad-target admission. An already admitted tracked matmul result may feed abs, while its established retained-gradient behavior stays intact. The existing negation methods and their eight complete fixture objects are unchanged.

The planned application gate retains the original 40 Autograd cases and appends eight abs cases to each independently built image: 48 cases, 608 actions and 334 captures per image, including the two original returned-lifetime observations. All eight ordinary Tensor baseline cases, six native refusals, existing process/resource limits and 18 earlier host boundaries remain. Two additional closed-Tensor abs calls must send no frame. New cases cover method/operator equivalence, explicit seeds, both zero signs, empty tensors, tracked and untracked ranks, branch accumulation, released intermediates, held gradients after clearing, multiplication and an already retained matmul result.

The same complete fixture feeds the pinned Torch reference with all eleven provenance checks. Each explicit gradient action still performs exactly one real Tensor.grad read. The warning repair captures only the precisely specified UserWarning for the recorded non-leaf, requires-grad, unretained None-gradient state, checks every warning record and restores the filters. The policy, observer helpers and standalone warning controls are unchanged; unexpected warnings and nonempty process stderr remain failures.

Runtime admission binds the original main3908 source, 64 units, both cold builds, all 132 paired products, original ELF and stack readers and 32,732 external call rows. No HIA, Owner, compiler, image or default-profile implementation changes here. The original 221 selected bodies and getw provider repair stay independently bound. The abs source extension binds 92 complete bodies across 21 modules and explicitly lists 203 unexpanded successors; it is a selected source proof, not a new full transitive proof.

This delivery is SOURCE_ONLY. The complete source, native application and reference workflow must run and its complete evidence must be received before the added numerical scope can pass. Existing failures, canonical current800 behavior and global coverage counts remain unchanged.
