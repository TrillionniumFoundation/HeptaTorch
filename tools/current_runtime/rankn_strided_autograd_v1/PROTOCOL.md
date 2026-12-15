# F32 direct-leaf rank-N AsStrided autograd

This package adds actual HIA graph construction and backward execution over the complete fixed 2350 source. The first emitted successor has 2394 functions. Python emits and checks source text, builds the native image and observes recorded bytes; Tensor reductions, overlap accumulation, gradient allocation, gradient binding, public reference counts and release execute in HIA.

The complete 2350 source is recovered byte for byte by `compose.py`. The original `private_tensor`, `rankn_descriptor_valid`, `rankn_adview_common_private_base` and `command` bodies remain intact under explicit previous-function names. Their new wrappers try the inherited path first and add the checked F32 descriptors or opcode route. All other parent function bodies remain byte-identical. Existing 60014 noAD behavior is retained.

## Implemented and qualified scope

The new entry admits an F32 differentiable leaf with rank 5 through 64, contiguous logical layout and at most 256 logical elements. A view may have any independently validated nonnegative strides, including zero or positive overlapping strides, rank 5 through 64 and at most 4096 logical elements. Empty views and empty leaves are included. The view shares the actual leaf Storage and Version and retains both its root relationship and an operation-44 graph edge. Its input must be the direct leaf; chained differentiable views are refused.

Backward takes the view and an explicit contiguous, finite F32 seed of exactly the view shape. The native graph supplies the parent; the caller does not supply a separate VJP base or manually assign a gradient. The result is bound to the leaf's native `.grad`. The fourth backward remains supported after the third uses `retain_graph=False`, matching the metadata-only graph behavior observed in the fixed reference population.

The frozen `tests/rankn_strided_autograd_v1/cases.py` contains 2088 recipes and 8352 backward calls. It covers every rank from 5 through 64, differing parent/view ranks, source padding and nonzero offsets, transpose/gapped/partial/positive-overlap/zero-stride/empty views, views outside the leaf's logical interval but within its Storage, cancellation, signed zeros, subnormals, vector reduction tails and several zero-stride axes. The population digest is `0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a`.

All leaves in that population use canonical contiguous strides. **Noncanonical contiguous leaf layouts, including size-one axes with zero strides, are not numerically qualified by these 2088 recipes.** The fixed PyTorch gradient layout contract can clone such a first gradient, affecting its complete Storage and offset; the first HIA version does not implement that additional clone branch. This is an explicit open boundary, even though the current geometric admission can accept some such leaves. It must be resolved through an independently frozen population and a successor implementation, without changing the original 2088 recipes or results.

Other dtypes, ranks below 5, noncontiguous or nonfinite seeds, chained differentiable parent views, higher-order gradients, retained nonleaf gradients, general mixed operator graphs and Python warning/exception-message parity are outside this package's qualification. The implementation conservatively refuses backward after the shared Version changes. That refusal is a native protocol boundary, not a claim that PyTorch must refuse value-independent AsStrided backward in the same situation.

## Command layout

Each command is eight little-endian unsigned 64-bit words:

`(60015, 1, action, first, second, third, 0, 0)`

The existing request-local relative handle mechanism remains available. The protocol version, action range and both final reserved words are checked before handle lookup. Unary actions require both unused arguments to be zero. The backward flag must be 0 or 1. Construction checks the complete payload range before resolving its source handle.

| Action | `first` | `second` | `third` | Successful result |
| --- | --- | --- | --- | --- |
| 1 | Direct leaf handle | Geometry payload offset | Geometry bytes | Fresh differentiable view handle |
| 2 | View handle | Seed handle | `retain_graph` 0 or 1 | Integer 1; leaf `.grad` bound or accumulated |
| 3 | Leaf handle | 0 | 0 | Retained public handle to the currently bound gradient, or 0 for None |
| 4 | Leaf handle | 0 | 0 | Integer 1; native leaf gradient binding cleared |
| 5 | Accepted Tensor handle | 0 | 0 | Result 0 plus the complete metadata payload |
| 6 | Accepted Tensor handle | 0 | 0 | Result 0 plus all logical raw element bytes |
| 7 | Accepted Tensor handle | 0 | 0 | Integer 1; one public reference released |

The geometry payload is the unchanged rank-N wire format:

`(dtype, rank, storage_offset_elements, complete_storage_elements, sizes..., strides...)`

It has `32 + 16 * rank` bytes. Dtype is 0 (F32). Creation reuses the full original geometry, capacity and ownership checks, with a reversible specialization allowing the already validated differentiable direct source. It does not temporarily clear requires-grad flags. The view has its own geometry owner and shares the source data Storage and Version.

Action 5 returns these 14 words followed by all sizes and strides:

`(1, dtype, rank, numel, offset_elements, storage_elements, storage_handle, version_handle, version, requires_grad, is_view, view_flags, geometry_hold, geometry_bytes, sizes..., strides...)`

In this bounded graph family `view_flags` is 1 for a true view and 0 for a direct leaf or gradient. Action 6 preserves raw F32 words. Gradients can have a nonzero offset and a backing Storage larger than their logical element count. Inspecting only the logical values is insufficient to qualify that behavior.

Successful responses use the inherited four-word response header and optional payload. Failed frames use the inherited complete error response and commit no partial results. A stale or inaccessible public handle produces status 1; invalid geometry or shape produces status 2; an unsupported protocol/domain produces status 7; native resource failure produces status 8; invariant corruption produces status 9. The complete frame transaction also rolls back previous commands in that request.

## Backward and ownership behavior

Zero-stride axes are reduced from the last axis toward the first, using native specializations of the existing F32 reduction helpers. Their complete original bodies and arithmetic order are recovered by the emitter's inverse records. The resulting contributions are copied or accumulated at their actual Storage positions. Positive-stride overlap uses ordered native F32 accumulation. No host Tensor arithmetic substitutes for those operations.

The first gradient Storage covers the effective parent/view storage interval, including values outside the leaf's logical span where the observed semantics require them. Empty results use canonical contiguous gradient geometry. The first bound gradient has Version 1; subsequent accumulation updates the existing gradient and advances its Version. Clearing the binding and rebuilding produces the observed `1, 2, 1, 2` sequence across the four original calls. Accumulation changes only the existing gradient's logical addresses and preserves its other Storage bytes.

Gradient getters retain the actual bound Tensor. Releasing all public gradient handles leaves the native leaf binding intact. Clearing `.grad` removes that binding; an independently retained public gradient can survive. Releasing the public leaf handle leaves the graph and view root references alive, and backward can still reach the privately retained leaf. Releasing the final view and all other owners reclaims the graph, gradient, geometry, data Storage and Version resources. Public handle generations prevent a released handle from acquiring later access when a row is reused.

## Build and verification entry points

Run builders and readers with `python3 -I -S -B` and assertions enabled.

`compose.py --parent <exact2350.hepta> --output <fresh-directory>` regenerates the HIA emission, checks every clone inverse, checks all source bytes, preserves the complete parent inverse, validates the function inventory and native dependencies, and emits `aggregate.hepta` plus `source-admission.json`.

`build.py --compiler <fixed-compiler> --linker-image16 <fixed-linker> --parent <exact2350.hepta> --output <fresh-directory>` performs two independent cold native builds. Omitting `--parent` and providing the fixed `--linker` additionally reconstructs the complete historical 2350 parent chain. The complete original compile/link process machinery is preserved by a counted whole-source inverse. Build-only status is not numerical qualification.

`recheck.py --build-report <paired-report> --source-sha256 <complete-source-sha> --native-sha256 <complete-ELF-sha> --output <fresh-json>` regenerates the whole parent inverse and rereads every bound input, complete original native process stream, complete product and original coordinator receipt from both cold builds. It also handles the full reconstructed-parent route.

The numerical `native.py` and complete `replay.py` live under `tests/rankn_strided_autograd_v1`. They retain and reread all original requests, responses, actual reference rows, full Owner states and producer sources. They compare the complete gradient Storage, offset, values, Version, live identity continuity and declared graph relationships. The independent decoder checks all 84 descriptor words and all eight Owner tables, including private gradient bindings and root references. `negative.py` operates only on independent complete private copies, preserving the original evidence and unchanged comparison functions.

Each phase writes its own explicit status. Source emission, paired compilation, original numerical execution, pure readback, corruption controls, resource controls and historical regression gates are separate claims. No parent qualification or full-PyTorch completion is inferred from an additive source inverse.
