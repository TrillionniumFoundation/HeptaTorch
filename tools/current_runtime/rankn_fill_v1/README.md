# Direct native rank-N typed fill_

Opcode 163 writes a destination-dtype scalar word directly through an existing
CPU Tensor's logical geometry. The operation bodies are explicit HIA, compiled
by the fixed native assembler and linker. Python provides source composition,
test inputs and evidence readers; tensor writes execute in the native image.

## Frozen identity

| Item | Value |
| --- | --- |
| Complete HIA functions / compile units | 1,504 / 28 |
| Parent | Exact shape-views1498 source |
| Source SHA-256 | `a6777a917fc3a59043aa9b2e3e1692c41fb1109a8158fa56b5b129fdc1bb188c` |
| ELF SHA-256 | `0665ba7b83cc365b89c99030170a995559bbcc980210fee1f4107e79b8843c92` |
| Manifest SHA-256 | `4979c9ee38e613038fe06123a5cb3fe00f9cf166d024b9bb2edd4f09b2a53655` |

The composer admits the complete frozen parent inverse, six new functions, one
changed outer dispatcher and 1,497 unchanged parent function bodies. This is a
standalone profile; it does not include the independent gather1505 successor.

The operation returns the same original public handle. It writes every logical
destination address, preserving unrelated physical storage bytes. It creates no
Tensor, Storage, geometry hold or Version object. The enclosing transaction
engine still clones its Owner state; a successful call may relocate that Owner.
The existing shared Version increments exactly once, including for empty tensors.
Views keep their original real-root edge and share the same Storage and Version.

The scalar input is already a word of the destination dtype. This primitive does
not implement general Python scalar conversion or the tensor-valued overload.
See [PROTOCOL.md](PROTOCOL.md) for the exact request and admitted domain.

## Build and actual tests

```bash
python -I -S -B tools/current_runtime/rankn_fill_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session --output /absolute/new-cold
```

One complete durable cold build and the strict reader passed, binding all 28
objects, 29 original tool processes, full source inputs, linker request and ELF.
The normal native matrix passed 168 fixed recipes, 672 fills, 336 views, 2,195
frames, 11 native children and 2,184 complete Owner observations. The matrix
covers six dtypes, scalar and selected ranks through 64, contiguous/transposed,
strided/overlapping/zero-stride and empty layouts, offset changes, exact I64
extrema and signed floating zero. It also fills through a remaining view after
both public parent handles are released, then verifies final object reclamation.

The retained-byte replay passed all original frames and whole Owners. Its wire
encoding/decoding is independent; it deliberately shares the Cartesian semantic
checker with the native controller and does not claim a second numerical oracle.
The separate fixed PyTorch process completed all 168 recipes / 672 actual fills
and 336 view operations. Its independent pure reader passed all 1,512 observation
phases and 168 complete lifetimes, independently reconstructing geometry, raw
scalar stores, whole physical and logical bytes, Version changes, real-root/base
identities and weak-reference reclamation. The official wheel, three exact loaded
members, process maps, original four producer files and both complete process
streams are bound. This is not a claim about every installed dependency.

The [published checkpoint](../../../evidence/rankn-fill1504-native-20261212/README.md)
contains the complete small actual-reference archive and finite result receipts.
Complete cold-build and native-transport archives remain external to that
checkpoint; their absence is explicitly recorded.

The first execution attempt lacked a frozen transport dependency and stopped
before native requests. That failure is retained; the second attempt supplied
all 14 producer dependencies in a new directory without changing HIA bytes.

The build profile's `runtime_qualified: false` is a build-only declaration.
Finite result records are separate. Original35 qualification on this image,
autograd, complete dtype/device/API contracts and full PyTorch completion remain
open. The canonical default is unchanged.
