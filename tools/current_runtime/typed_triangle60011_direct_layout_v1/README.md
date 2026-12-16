# Direct typed-leaf layouts after acquire2440

This is a source candidate for a complete 2461-function successor of the fixed acquire2440 image. It changes nine complete parent functions and adds 21 private functions: twelve reversible copies of complete existing functions and nine layout, validation and copy helpers. Every other one of the 2431 parent functions is preserved byte for byte.

The complete acquire2440 parent has source SHA-256 `c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e`. Its actual source/two-cold result is run [49710782430](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49710782430). This increment does not inherit numerical qualification from that run or from any other image.

## New direct-leaf domain

The real input remains a Half or BFloat16 Tensor of rank 5 through 64 with between 1 and 262144 logical elements. The raw rank-n constructor is opcode147/version1, and the actual public leaf-enable operation is opcode202/version1. It is not the logical164 spelling used by older host WireAdapters.

The new direct-leaf role admits legal positive and zero strides below 2**63, actual aligned Storage offsets, extra Storage, holes, and overlapping logical addresses. Existing full descriptor, geometry, Tensor, Storage, Version and reference validators remain in the path. Empty leaves retain the exact original admission branch.

Forward remains60011/version2; typed backward and its public gradient operations remain217 or221/version3. Existing F32 public versions, Int32 and Int64 functions, and the old typed optimizer domain are unchanged.

## Actual first-gradient semantics

The fixed private Torch probe [49719827201](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49719827201), job153160415906, completed all192 graphs and1536 backward calls. Its complete official log has1034755 bytes and SHA-256 `70275915cdc8837e96fe26140aa8317ef339d1649f54fc569927bc217d2ad6fa`. This is a Torch observation; it is not execution of this new native source.

| Direct leaf | First gradient |
|---|---|
| C-contiguous, with or without a Storage offset | Independent canonical masked Tensor, Version0 |
| Non-overlapping dense permutation, with or without a Storage offset | Independent Tensor with the leaf's dense strides, Version1 |
| Positive holes, zero strides or positive overlap | Independent canonical Tensor, Version0 |

The implementation represents the distinction through real operations. A compatible canonical mask is adopted directly. A non-C dense layout gets a real fresh Storage and descriptor, copies each raw16 value to the matching logical address, and calls the original checked Version bump after the actual copy. There is no Version reset or synthetic Tensor identity.

Repeated direct backward first aligns the temporary contribution with the actual bound gradient layout. The complete original IEEE accumulation, its numerical predicates and its single bound-gradient Version increment are unchanged. Half/BFloat16 bits are copied by the original raw-word load/store functions, including signed zero and NaN payload bits.

## Internal identity, public view boundary and lifetime

A direct leaf still receives the real private op44 bridge required by the existing reference-count invariants. The bridge uses the source's actual Storage extent, Storage offset and full shape/stride geometry. It retains the real view root, creates the original graph record and complete64-byte221 metadata, and follows the original ordered graph destructor. The new bridge validator requires exact shape, stride, offset, Storage, Version and origin identity.

This increment does **not** add non-C public as_strided backward. The original public view constructor and complete old user-view scatter remain unchanged. Their old C domain and Version1 behavior remain intact. Public non-C view creation or backward must retain its existing atomic refusal; the internal identity bridge is not a public-view implementation. In particular, the private Torch probe also observed non-dense public views with different first-Version behavior. Those observations are retained as future work and are not claimed here.

The original global `tb220_grad_valid` and every typed optimizer parameter/numerical gate remain unchanged. New private gradient readers and publishers accept the additional dense layout while preserving the complete original public count encoding, idempotent getter, decrement, last release and graph collection bodies. The shared private-gradient hook adds only that checked gradient role.

The new source continues to use the complete original Owner transaction, clone, migration, extent release and error rollback. All ten Owner support bodies and all nineteen real aggregate imports must retain their full bytes and ABI.

## Admission and review

`patch.py --check-sources` reads every fixed producer, reconstructs all nine changed originals and all twelve borrowed bodies, and checks both directions of every complete edit. It preserves the entire original user-view binding region, gradient-retain/binding region and IEEE accumulation/error tail.

`apply(parent, whole_parent_identity)` requires the complete actual acquire2440 source. It validates all2440 original functions, all2461 result functions, all89 named preserved policies, all source order and bytes, every full candidate call ABI, and the complete Owner unit. It restores the whole parent source byte for byte. The receiving constructor must first re-execute the pinned complete acquire2440 constructor; a function count alone is insufficient.

The independent complete successor will use namespace `nested_options_int32_public_ad_direct_layout_v1`, profile `nestedint32publicaddirectlayout_2461`, and prefix `hianestedint32publicaddirectlayout`. Its builder and binder must use every actual final planner unit. They must not assume the parent's44-unit count.

At the time this source package was prepared, only hosted JavaScript source inversion and SSA/known-call review had run. Python preflight, HIA compilation and native numerical qualification remain pending. Required same-image gates include the full old supported3104 matrix, explicit migration of the four now-legal non-C direct refusals into real success trajectories, fresh non-C direct gradient values/layouts/Versions, clear and retained-old-gradient lifetimes, both typed engine orders, full physical Owner replay and corruption controls, unchanged resource limits, and explicit non-C public-view refusals.
