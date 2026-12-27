# Canonical owned graph ABI adapter

This package adds the existing native graph ABI 2 interface to the canonical Python client. The canonical `_native.py` encoder admits inspection query 7, and the graph node, saved metadata, parent edge and lease lifecycle adapter uses actual native handles. Numerical methods and all 82 HIA source files retain their frozen parent bytes. The matching client retains all 14 original files.

## Reproduce the source and recorded checks

From the repository root, with the five published parent packages present:

```sh
python3 -I -S -B tools/current_runtime/canonical_owned_graph_abi_r47_v1/materialize.py --output build/canonical-owned-graph-abi-r47
```

The default command reconstructs the frozen F64 parent, applies the exact two-file canonical overlay, validates its complete forward/inverse and AST scope, and checks the original builder's 64-unit graph and all 14 limits. It then losslessly reads the original before/after controls, complete four-case observations, request and response frames, and all 84 complete Owner captures. It does not execute the compiler, Torch, or the native binary.

## Recorded finite results

The fixed original cases are 1, 19, 199 and 217 from the unchanged 3,043-case plan. On native 67fbc61f60760e61e645a94c62ca04c8f41aa2c5795f26c205755f788fa9649a, the old canonical client matched 0/4 with 16 graph-query differences. The new canonical client matched 4/4 with no field differences. All three backward calls in each case succeeded on both clients; every non-graph observation is identical between the old and new canonical records. The baseline recorded 657 frames and 42 Owner reads; the candidate recorded 5,211 frames and 42 Owner reads, with complete fresh replay and clean native process exits.

The additional frames are real graph lease and parent-edge operations. Neither numerical values nor graph results are simulated in Python. The original legacy decoder remains byte-identical, and every other Tensor method outside construction, graph access and release is unchanged.

The full 3,043-case population has not been executed on this new canonical client. This package does not confer full SOURCE admission, full PyTorch compatibility, or the separate high-rank matching AccumulateGrad export repair. The original canonical failure and the first readback collector's tuple-to-JSON representation mismatch are preserved. The latter was corrected by comparing the complete serialized object; no native case, reference, comparator or Owner predicate changed.
