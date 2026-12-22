# Native logical selection and expand gradients

This capsule adds native F32 `select`, `narrow`, and `expand` graph operations for
inline ranks 0–4. It closes the twelve gradient-version failures in the public
softmax family: six offset/narrow cases and six broadcast/expand cases. It also
implements logical view gradients for overlapping parents, and an F32 reduction
iterator with the pinned Torch CPU accumulation order.

This is a bounded addition to the complete scalar64 SGD parent. It does not claim
that the full PyTorch rewrite is complete. F64 selection, higher-rank tracked
views, and multi-output `split`/`chunk` graph grouping are separate work.

## Qualified products

| Item | Recorded result |
| --- | --- |
| Parent source | `727cb1b5bc0447a77dec3b7ac353779956ca76d21918a3113dd37530d79d97d5` |
| Complete source | `227cbe61f9457bf86e9d7e4e9a5846bb837855917fdbc14e6a7a9ed438f8d548` |
| Native image | `2f899260f6d0cbcccefbe62533e3d46ad4566f47d2ab011b09a5b02d23808f85` |
| Core functions | 3,875; 15 added, 4 replaced, 3,856 parent bodies unchanged |
| Compilation units | 31, compiled afresh twice |
| Reproduced objects | All 31 objects and the final image identical |
| External ELF relocations | 32,648, leaving 120 of the fixed 32,768 slots |
| Original resource limits | All fourteen unchanged |
| Exact differential cases | 140/140 |
| Protocol and lifetime controls | 36/36 |
| Original strict softmax cases | 12/12 |
| Complete native frames | 5,613; clean EOF and successful process exits |

`expected-products.json` binds the complete source, manifest, compiler, linker,
objects, image, stack inspection and resource limits. `evidence/qualification.json`
is the combined result. `evidence/execution-records.tar.gz` contains 1,053 complete
files, with 5,929,798 logical bytes, including every recorded native transport
session, the exact client sources and build process records. `evidence/records.json`
checks every archive member by SHA-256 and size after an independent readback.

## Native semantics

Public `narrow` and `select` previously lowered to generic `as_strided`. Those
operations have different backward graphs in Torch. A generic strided-view
backward creates a scatter buffer with its own version history. Logical select
and narrow backward create a fresh zero gradient and copy selected logical
positions into it. Their first gradient version is therefore normally zero,
followed by the existing accumulator's increments on repeated backward.

The new selection backward reads the incoming gradient by logical index. It does
not collapse a parent's overlapping or zero-stride positions. This matters for
retained intermediate gradients, even when the eventual storage-root gradient
would happen to agree.

Expand records the logical axes it introduces or changes. Its backward sums only
those axes. The iterator orders and coalesces reduced dimensions, then uses the
pinned scalar/AVX2 cascade accumulation order. It supports noncontiguous and
zero-stride incoming gradients without using Python arithmetic. The differential
matrix compares raw F32 bytes, including signed zeros and the tested quiet and
signaling NaN payloads.

An expand with unchanged non-scalar shape forwards the incoming gradient's
ownership kind. A scalar expand follows scalar sum-to semantics and creates a
fresh result. Empty expansions produce the correct zero gradient. Gradient
clearing, repeated backward, storage ownership and version identities use the
existing native accumulator and lifecycle machinery.

The only replaced parent functions are `command`,
`shape_previous_gradient_direct`, `shape_previous_partial_apply_node`, and
`shape_previous_incoming_describe`. All generic `as_strided` and existing
`to_sum_*` function bodies remain byte-identical to the parent. The new graph tags
are 60131 for select, 60132 for narrow and 60133 for expand.

## Wire protocol

Each command is an ordinary atomic-frame command and returns an owned public
Tensor handle with an empty payload.

| Command | Eight words |
| --- | --- |
| Select | `(60131, 1, 1, handle, dim, index, 0, 0)` |
| Narrow | `(60131, 1, 2, handle, dim, start, length, 0)` |
| Expand | `(60132, 1, 1, handle, dimensions_payload, rank, 0, 0)` |

The expand payload contains `rank` signed little-endian 64-bit dimensions. Existing
native geometry rules handle dimensions, negative indices, offsets and strides.
Schema, action and reserved-field failures return status 7; invalid handles
return 1; selection axis/index and narrow-start failures return 2; malformed
payload ranges return 100. Scalar select returns 2 and scalar narrow returns 7.
The standalone capsule admits F32 inline tensors; composition with a later F64
selection capsule can deliberately extend that dtype admission.

The tests exercise rejection without state changes, session recovery, rollback
of an earlier SGD mutation or view allocation in a failing frame, release of a
computed parent while a view remains live, and saved-view mutation rejection.

## Rebuild and run

From the repository root, using a completed scalar64 SGD build:

```sh
python3 -I -S -B tools/current_runtime/view_grad_version_v1/build.py \
  --parent-build /path/to/qualified-sgd-build \
  --output /tmp/view-family-build
```

The wrapper also accepts `--joint-build`, `--archive`, or `--packet` to reproduce
its prerequisites. It checks the parent identities, derives the four complete
function replacements, validates the three accumulator derivations, composes all
3,875 source functions, recompiles every unit, runs the linker and stack inspector,
and verifies every frozen product. Output must be a new directory.

`bindings.patch` is the reviewable public routing change used by this capsule.
`propose_client.py` can generate that patch and an isolated client copy from the
recorded pre-routing client. It never edits the shared input file. A combined
runtime may integrate its own feature-gated public routing instead.

Run the numerical checks with the repository-pinned Torch 2.15.0+cpu environment
and AVX2 dispatch, pointing `--bindings` to the corresponding client:

```sh
ATEN_CPU_CAPABILITY=avx2 python3 tools/current_runtime/view_grad_version_v1/test_views.py \
  --binary /tmp/view-family-build/cold/heptatorch \
  --bindings /path/to/client --output /tmp/view-family-matrix
python3 tools/current_runtime/view_grad_version_v1/test_protocol.py \
  --binary /tmp/view-family-build/cold/heptatorch \
  --bindings /path/to/client --output /tmp/view-family-protocol
ATEN_CPU_CAPABILITY=avx2 python3 tools/current_runtime/view_grad_version_v1/test_softmax.py \
  --binary /tmp/view-family-build/cold/heptatorch \
  --bindings /path/to/client --output /tmp/view-family-softmax
```

The softmax adapter only changes the client import path. It executes the original
comparison functions without changing their byte, shape, stride, offset, leaf,
requires-grad or version checks. `pack_evidence.py` verifies the two independent
builds and all three result sets, captures the full sessions, and reads its own
archive back before reporting success.

The reduction order was checked against the fixed wheel-build commit's
[SumKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/SumKernel.cpp)
and
[TensorIterator.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp).
The accumulator derivation starts from the complete native parent's existing
MSE reduction helpers, with complete generated HIA bodies retained in `functions/`.
