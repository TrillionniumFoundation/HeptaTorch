# Native arbitrary-stride true views, version 1

This HIA extension adds opcode 60014 over the exact 2,322-function common parent. It creates a no-autograd Tensor view with explicit sizes, strides and storage offset, sharing the original Storage and Version and retaining the flattened root Tensor. The complete parent and every inherited non-router function are preserved byte for byte.

## Protocol

The eight command words are `(60014, 1, 1, source_handle, geometry_offset, geometry_bytes, 0, 0)`. The payload consists of u64 words `[dtype, rank, offset_elements, storage_elements, *sizes, *strides]`, with exactly `32 + 16 * rank` bytes. Dtype and storage size are checked against the live native source; they do not authorize reinterpretation or resizing. The source may itself be a view. Relative same-frame handles use the inherited public handle resolver.

The native constructor reuses the complete `rankn_create_from_wire` geometry validation and allocation path. It then calls the inherited `to_view_root_retain` and validates the resulting descriptor. A successful response returns a new canonical public Tensor handle, with an empty payload. View creation changes no data bytes or Version value. The original frame transaction owns rollback if header, geometry, root retention or allocation fails.

The representation supports dtype IDs 0, 1, 2, 4, 5 and 6; rank 0 through 64; nonnegative sizes and strides; zero and overlapping strides. The inherited constructor retains its storage limit of 16,777,216 elements, offset limit of 1,073,741,824 bytes, bounded nonempty dimensions and checked element-count arithmetic. These are explicit native capacity limits. Negative strides and autograd-enabled sources are outside this entry's scope.

## Reproducible build

`compose.py` admits only the complete common-parent source SHA-256 `c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e`. It checks that 60014 is absent from every parent byte, preserves the old router by an invertible rename, verifies the complete transitive native helper closure, and reconstructs every original parent byte. The successor contains 2,326 functions. The new aggregate source is 7,230,559 bytes, SHA-256 `6888d5222a0a430a0a68a7aef3b3ba2f32dadaa2fac44406f593348cb0a7d545`.

`build.py` derives the unchanged cold-build machinery from the pinned original indices builder, checks its full inverse, and performs two separate complete builds. `recheck.py` derives the original complete product reader through a checked full inverse and requires an explicit expected native SHA-256. A cold-build result proves the build only. Native lifetime checks and actual PyTorch comparison have their own reports; neither the parent runtime's qualifications nor full PyTorch coverage is inherited from composition.
