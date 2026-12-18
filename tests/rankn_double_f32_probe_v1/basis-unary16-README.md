# F32 rank-N nonleaf graph observation

Sixteen literal cases cover rank 5 and rank 64, sigmoid and tanh before and
after matmul, and the original backward opcodes 57 and 58. Inputs and explicit
seeds are contiguous F32 tensors containing fixed dyadic literals. This package
computes no expected mathematical outputs.

The observer derives from the complete frozen retained16 F64 observer. Its
original source and complete reverse edit record are retained. All underlying
Owner, Tensor, Storage, Version, Saved and extended-geometry assertions remain
unchanged. The source index binds every original dependency. Successful cases
exercise retained backward, gradient reads, gradient clearing with held public
gradient handles, freeing backward and an after-free error. Partial58 retains
its full four-word visited/leaf/failure payload; ordinary57 retains its original
success and transactional error response. Refused operations remain explicit
incomplete cases, with all original Owner rollback assertions and final cleanup.

Every original fourteen-field tensor snapshot is preserved, including logical
and complete physical storage bytes and the actual VersionCounter. The F32
fixed-reference package runs actual PyTorch separately under the original
private lock, original eleven provenance predicates and complete custody checks.
Source admission is not numerical qualification. This initial scope does not
qualify arbitrary shapes, strides, broadcast, shared edges or active nonleaf
retain_grad.
