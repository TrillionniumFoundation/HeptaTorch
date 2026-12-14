# Rank-N preserve-format clone on the common 1877 image

This new layer adds opcode 185 to the exact common1877 source
ef404b2fec21c5651c2dbdd9becf13a12781752759503385811e7c8912efb38b.
It contains 1,888 HIA functions in 35 actual compiled units. All 1,876 parent
functions other than the outer dispatcher remain byte-identical; the entire
parent dispatcher is retained as the fallback. Removing the eleven new
functions and restoring the dispatcher reconstructs every original parent byte.

This is a newly authored implementation. No unpublished earlier opcode-185
candidate has been recovered or silently merged. The older clone143 path and
its rank-at-most-four descriptor allocation remain unchanged. Their historical
qualification is not transferred to this image.

## Protocol and finite scope

The request is eight unsigned 64-bit words:

    (185, 1, 1, source_handle, 0, 0, 0, 0)

The response uses the existing four-word rank-N header:
opcode, status, new Tensor handle, and payload byte count. The payload is empty.
Version, action and every reserved field are validated; the only accepted action
is preserve-format clone. Existing handle, descriptor, geometry, view and
transaction predicates remain in force.

| dtype code | Element type | Width |
| --- | --- | --- |
| 0 | F32 | 4 bytes |
| 1 | Bool | 1 byte |
| 2 | I64 | 8 bytes |
| 4 | F64 | 8 bytes |
| 5 | F16 | 2 bytes |
| 6 | BF16 | 2 bytes |

The scope is CPU, ranks 0 through 64, the six existing tensor dtypes, root
tensors and the previously admitted retained views, without autograd history.
Gradients, mixed-dtype promotion and other memory-format actions are not
implemented by this new opcode.

Every successful result uses a new Tensor, Storage and Version through the
existing rank-N allocator. Its offset and version are zero, it is not a view,
and it has no autograd state. Inputs are read without being mutated. The
independent execution suite must verify full Owner identity and lifetime,
including result survival after the input is released, output mutation
independence, and reclamation after the final release.

## Exact layout and byte-copy design

The source inventory retains the complete TensorFactories.cpp and
ExpandUtils.cpp from fixed official PyTorch commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, with their original project license.
The production runtime does not execute these C++ files or Python.

The implementation preserves every original stride when the input is
non-overlapping and dense, including empty and single-element tensors. For
other supported strided tensors, it uses the stable reverse-axis insertion
ordering from infer_dense_strides: zero strides make the comparison ambiguous;
unequal nonzero strides order the dimensions; equal strides use the input
extent as the tie rule. It generates a dense output in that axis order.
A gapped or overlapping input is not assumed to produce a particular fixed
contiguous ordering.

The comparator reads element strides directly. It does not multiply large
input strides by a fixed floating-point width. Allocation, validated linear
offsets and raw loads/stores use the actual input dtype width. Copying does not
perform arithmetic, cast dtypes, or intentionally canonicalize NaN payloads or
Bool storage bytes. Literal fixed-Torch observations remain the qualification
authority for those byte-level behaviors.

## Cold construction and admission

    compose.py --parent <complete-common1877.hepta> --output <new-directory>

This reconstructs the new source from explicit added HIA functions and verifies
the entire parent inverse, all transformations, complete inventories and unique
SSA definitions.

    build.py --parent <complete-common1877.hepta> --compiler <fixed-compiler>
      --linker <fixed-32MiB-linker> --output <new-directory>

This performs a new partition and cold compilation. The --check-only option
does not claim native execution.

    check_build.py --build-report <native/build.json> --binary <native/heptatorch>
      --output <new-report.json>

This binds all original compiler/linker process receipts, full inputs, object
bytes, exact linker request, ELF and stack result. It loads the entire unchanged
original 6fd20e73... cold-build reader. Only the explicit production profile,
previously qualified 32 MiB linker identity and link-input budget are adapted.
The adapter also reconstructs the exact common1877 bytes from the actual
retained runtime.

Use --first <first/native/build.json> --second <second/native/build.json>
for two original cold builds. Restored copies cannot serve as a second cold
execution.

The production profile records build identity only. Numerical qualification,
controls and physical replay are separate reports under the independent
tests/rankn_clone_common_v1 suite. A successful cold build does not qualify
clone semantics, inherited operators, or the full PyTorch contract.
