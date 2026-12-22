# F64 no-AD global mean candidate

The existing public command (4, 8, handle) now accepts F64 inputs with rank <= 4,
numel <= 256 and requires_grad=0, and creates an independent scalar F64 Storage
and Version. Empty input uses the original division helper's 0/0 behavior.
Original F32 mean, F64 sum and other reduce operations delegate to unchanged
reduce. Axis mean and tracked F64 mean are outside this increment. Canonical
Tensor.mean's F64 rejection remains unchanged.

## Source and baseline

The current parent is the 4010-function Version/retained component e3634d6177ae651830e234e5d2707738e9c4245c
and source return 8068dd7a987f007ab1d30701d2e5c010e172a0f9.
All six parent function edits, five helpers and 63 complete units are preserved.
Unit58 adds one helper and changes one original caller's callee.

derive-composition.js exports deriveF64MeanComposition(input, bodies, helpers).
bodies is keyed by complete Git blob identity; helpers.identity returns Git-blob,
UTF8-length and SHA256. The fixed input binds every full body. The program checks
the complete unit forward/inverse, component inverse to the current parent,
unchanged original functions, local DFS definition order and the exact sorted
nonlocal import set. Counts 4011/4039 and call budgets are source expectations
pending the original full-image constructor, not runtime results.

## Actual suite interface

native-qualification-v1/api_extension.py exports native_api_class(base) and
torch_api_class(base). Each adds only mean_direct(tensor). Native uses the
unchanged Runtime lock, live-object guard, framed exchange and adoption; Torch
calls actual torch.mean. Supply the original main54 API classes. Constructors
remain NativeAPI(base, output, runtime, observer) and TorchAPI(base, output, torch).

suite.run_suite(api, plan) returns heptatorch.f64.mean-noad.actual-suite.v1.
There are 36 paired cases, 12 native-only controls and one final original native
empty Owner proof. Paired rows contain exactly name/status/observed. Original
reads, payloads, errors and cleanup attempts remain in observations/errors/
cleanup/checkpoints and original atomic suite-progress.json. Native progress is
under the NativeAPI output; Torch progress is under the original ProgressAPI
output. The runner must preserve those files even if run_suite raises.

PASS_F64_MEAN_NOAD_LOCAL_CHECKS describes one backend's local checks.
compare_paired(native_report, torch_report, plan) returns all 36 complete
comparisons and a strict cross-backend status. Its FAIL result must remain FAIL.

Released-handle controls expect original status1 through unchanged opcode4
argument conversion/public_node. Domain and invalid-operation controls expect7.
These are source-derived expectations until actual execution. Failed raw frames
compare original Owner bytes identity, pointer, length and live state, including
successful mean followed by invalid operation within the same atomic frame.

## Numerical limits kept visible

The implementation uses original sequential F64 addition followed by division.
Fixed Torch CPU mean uses sum_out(...).div_(dim_prod), with vectorized/cascade
sum possible. General bitwise equivalence is not claimed. The actual plan includes
severe cancellation at lengths8/16/32 and transposed16 so the actual fixed Torch
comparison exposes any differences. No source prediction is used as oracle.

Finite/Inf/signed-zero compare by exact IEEE words without tolerance. NaN compares
by class; all original sign/payload bytes remain in observations. Common complete
geometry/dtype/storage-size/offset/Version/requires_grad/is_leaf compare exactly.
Storage/Version identities are relational within a process, with raw identities
retained separately. Torch CPU capability and thread counts are recorded without
changing them.

This package claims no CPython, compiler, native or Torch execution. Those remain
the responsibility of the independently bound qualification build and run.
