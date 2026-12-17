# F64 direct-leaf CloneBackward candidate

This independent source-only candidate extends the exact common2712 source
`5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026`.
It has not been compiled, run natively, or compared with a fresh Torch oracle.
The complete original 2,712-function source remains reconstructible byte for
byte. No command number, descriptor field, or external function is added.

The intended new domain is an owned F64 direct leaf, rank zero through four,
with at most 256 logical elements. Generic clone selects preserve format;
the existing memory-format clone route retains its original contiguous,
preserve and rank-four channels-last forward implementation. All other dtype
and no-gradient inputs keep their complete original fallback bodies. Inputs
outside the new F64 graph domain receive an explicit refusal.

The result has independent Tensor, Storage and Version objects and a real
op17 graph edge. Native backward copies the incoming gradient bits without
floating-point arithmetic. Dense leaf gradients copy every original leaf
stride, including zero strides on singleton axes; nondense leaf gradients
are contiguous. A root gradient still held by backward takes the copy branch:
its first dense leaf gradient has Version 1, and a nondense gradient has
Version 0. Existing leaf accumulation remains the complete original HIA
implementation. The candidate also supplies the identity edge to the existing
four F64 unary backward operations, without changing their arithmetic bodies.
Those combinations require their own actual gates before any acceptance claim.

The clone edge saves no tensor values. Its original graph ownership remains
live until its graph references are released; retain_graph=False therefore
does not manufacture a consumed Saved value. A retained clone gradient uses
a distinct contiguous first copy. All allocation errors remain inside the
existing complete transaction and command cleanup.

Seven original functions have explicit preserved aliases: clone,
native_memory_format_clone, f64ad_node_valid, f64ad_chain_check, f64ad_step,
f64ad_backward and tensor_row_release. The new private namespace is f64clone_.
The seed-version repair, f64ad_empty_like, shared gradient assignment and
accumulation, and the entire command dispatcher remain byte-identical.

The initial source experiment generated 2,724 functions and checked all 19
new or retained-alias bodies with the original complete block validator.
The first setup attempt failed because the sparse local checkout did not
contain the original checker. That failure is preserved separately and is
not a native failure. The second attempt completed source inverse and block
checks. A later setup attempt imported the package from an incomplete temporary
directory hierarchy and refused before generating any native source. Its full
error remains in evidence/source-attempt3.json. The complete composition check
then passed from the proper repository hierarchy with six byte-pinned original
producer files, all 346 transitive HIA dependencies, all 312 emitted call ABIs,
the original read-only instruction allowlists, and the entire u64 dispatcher
partition. Five deliberately corrupted full-source candidates were refused.
The source remains 8,968,991 bytes with SHA-256
cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee.
These are source checks only. Fresh numerical and lifecycle fixtures, actual
cold compilation, and native qualification remain work in progress.

The shared HIA DSL is pinned to its complete 37,691-byte SHA-256
67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1
before it is imported. The composer accepts only the exact common2712 parent:

```sh
python3 -I -S -B tools/current_runtime/f64_clone_autograd_v1/compose.py \
  --parent /absolute/path/to/common2712/aggregate.hepta \
  --output /absolute/path/to/a/new/source-directory
```

The complete source proof is evidence/source-admission-v1.json. It does not
substitute for the pending first native clone/backward test of op17, parent
references, independent Storage and Version, and complete transaction cleanup.

The gradient-layout design follows the fixed Torch implementation at commit
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457:

- torch/csrc/autograd/functions/accumulate_grad.h
- torch/csrc/autograd/utils/grad_layout_contract.h

This package does not claim completion of the PyTorch rewrite or transfer any
older runtime's numerical qualification to this candidate.
