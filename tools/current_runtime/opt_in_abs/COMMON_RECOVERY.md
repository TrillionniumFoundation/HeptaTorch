# Common-image abs recovery adapter

`project_common.py` exposes `project(parent: bytes) -> bytes` for the common native HIA image. This is a newly reconstructed adapter with a new source identity. The unavailable local adapter commit and its old run reports are not claimed as recovered.

The projector extracts the exact two original PR118 sign-mask word functions from the frozen `prepare.py` template, checks their concatenated SHA-256, and reuses the existing F32/F64 rounding allocation and traversal functions. Only their per-element dispatch call changes. The new ordinary unary operation 26 route accepts F32 and F64, preserves the previous fallback for other operations, and retains the traversal's no-grad, zero-offset and contiguous-layout admission.

`admit_component(final_source)` verifies the complete four component function bodies, six route blocks, and reachability from the unary entry. It permits later independently reviewed projectors to add other routes while preserving those exact component bodies. Full final source, manifest, compiler processes, object files and ELF binding remains the responsibility of the actual common-image qualification.

This initial recovery commit contains source only. No native Tensor test result or full PyTorch parity is credited by this commit.
