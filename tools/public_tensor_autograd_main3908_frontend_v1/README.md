# Native Tensor and first-order Autograd on main3908

The explicit main3908 Tensor API now includes tensor.neg() and the unary -tensor operator. Both use the existing native F32 negation operation. Python manages the session, Tensor handles and public API; the forward values and gradients are calculated by the original HIA service.

With the qualified dtype package and this source package installed, an existing Runtime can be used as follows:

    x = runtime.tensor([1.0, -2.0], requires_grad=True)
    negative = -x
    equivalent = x.neg()
    loss = negative.sum()
    loss.backward()
    gradient = x.grad
    x.grad = None
    # gradient remains an independently owned Tensor until it is closed.
    gradient.close()
    loss.close()
    equivalent.close()
    negative.close()
    x.close()

The finite negation domain is CPU F32 with ranks zero through four and ordinary first-order gradients. Shape, logical values and both zero signs are observed as complete native binary32 bytes. The metadata query does not itself carry a dtype tag; the existing source-owned F32 constructor and operation domain remains the basis for dtype interpretation. Negation does not widen the existing matmul-operand or retain_grad target domain. A previously admitted tracked matmul result may feed negation, and its existing retained-gradient behavior remains unchanged.

Every pre-existing Tensor and Runtime method remains byte-identical. The three additions reuse the original lock, live-handle and Owner checks, handle adoption, metadata and release paths. A metadata failure releases the newly adopted result and preserves the primary exception if cleanup also fails. Gradient caches, public91 publication, public92 clearing, the request journal and final Owner closure retain their original implementation.

The planned application gate runs all 32 existing Autograd cases plus eight negation cases on each independently built image. That is 40 cases, 508 fixture actions and 277 observations per image, including the two original returned-lifetime observations. All eight ordinary Tensor baseline cases, six native refusals and original process/resource limits remain. New cases include method/operator equivalence, explicit seeds, both zero signs, empty tensors, ranks zero through four, shared branches, repeated backward, held gradients after clearing and parent release, and a retained matmul result. The same complete fixture feeds the strictly pinned Torch reference with all eleven provenance checks.

Runtime admission still binds the complete original main3908 source, 64 units, both cold builds, all 132 paired products, original ELF and stack readers, and 32,732 external call rows. No HIA, Owner, compiler, image or default-profile code changes here. The original 221 selected bodies and the separate getw provider repair remain independently bound. The negation source extension adds 35 complete route/body bindings across 12 modules and explicitly lists unexpanded successors; it does not claim a new proof of the full transitive runtime.

This delivery is SOURCE_ONLY. A source derivation or a prior image result does not qualify the new Tensor calls. The complete source, native application and reference workflow must run and be received before the new numerical scope can be marked passed. Existing failures, canonical current800 behavior and global coverage counts remain unchanged.
