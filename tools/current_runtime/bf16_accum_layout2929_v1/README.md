# Incoming gradient layout: actual2934

This isolated HIA candidate starts from the complete actual2929 source and fixes the original special-value population's BF16 accumulation discrepancy: fixed Torch expects `0x7fc0`, while actual2929 produced `0xffff` on the second backward.

The original arithmetic functions, value loads, stores and global conversions remain unchanged. Clone backward carries the original incoming seed layout separately from its materialized contribution. Nonempty direct-view backward carries the original leaf layout. An empty view carries private context 0, because fixed PyTorch returns canonical zeros before its final `as_strided` operation. A dense transposed HIA contribution does not necessarily have that incoming layout.

For private context 0, a new pure helper scans logical axes from last to first, ignores singleton axes, and extends only the trailing region whose output strides also match canonical strides. The existing arithmetic retains a 32-element vector prefix within each shared region, including a scalar tail. This preserves common inner extents such as 33 in an outer transpose. The branch requires the original inplace addition: left equals output and action equals 1. It never dereferences Tensor 0 or allocates temporary metadata. Each product is guarded by division by the positive axis size; the helper adds no new element-count cap.

## Exact source and actual cold build

The successor changes two complete backward bodies, preserves both original bodies as exact aliases, and adds three helpers: 2,934 functions in total. The composer independently restores the entire actual2929, frozen2925, actual2912, actual2904 and actual2895 source bytes. All remaining 2,927 original functions, original nonfunction bytes, Version, retained-gradient and cleanup bodies remain unchanged. Every emitted function passes the original SSA/block and call-arity checker; the full graph remains acyclic with no new external imports.

The source-preview job `1a286864c92-774e-3a4d` completed with exit 0, both stream EOFs and no stderr. The successor is 9,706,126 bytes with SHA256 `3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b`.

The unique cold job `1a2868849c6-774e-3a73` completed with exit 0, both stream EOFs and no stderr. It performed 55 fresh compilation units and one link, with all 17 inputs unchanged and all three outer processes captured. The observed executable is 11,116,544 bytes with SHA256 `1e477a19ae7a4b183081e97b2325af12518c7392430403117820226b9f8ceda7`. The complete original artifact reader is separately bound to this exact source, executable and original inputs.

This checkpoint records source validation and the actual cold build. The new original-special4, empty-view and original876 numerical gates are reported separately only after their actual complete terminal records. No actual2929 numerical qualification transfers to this executable. Earlier2933 source previews were never cold compiled and are not numerical results. Earlier2934 source-preview v1 has an unknown launch state; its revised v2 has a separate source identity and actual successful terminal.

The original actual2929 failure, including all original expected/actual hex, Version and complete Owner observations, remains preserved. This work does not establish a complete PyTorch rewrite.
