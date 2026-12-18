# Owned F32 AMSGrad fixed-reference matrix

The five lifecycle/dyadic cases in `test_native.py` have executed successfully
on the exact native image documented in the component evidence. The files in
`fixed_reference/` and `compare_fixed.py` define the next independent numerical
comparison. A completed fixed-reference observation and native comparison are
required before these tests may claim a pass; source presence is not execution.

## Predeclared cases and policy

There are 16 cases and 187 planned optimizer snapshots. Adam and AdamW each
include standard Python literal hyperparameters and the exactly decoded F32
hyperparameters carried by the existing wire API. The two modes are retained
and reported separately. Defaults include beta1=0.9, beta2=0.999 and eps=1e-8;
additional continuous trajectories use beta1=0.8, beta2=0.95, eps=1e-5,
weight decay and maximize. Other cases cover ordinary non-AMSGrad controls,
strided parameters, empty tensors, None versus defined zero gradients,
signed-zero vectors, NaN gradients and mutation of the published maximum.

The comparison policy is fixed in the byte-pinned matrix before observation:
absolute tolerance 1e-6, relative tolerance 1e-5, equal NaN categories and exact
signed zeros. Every available native shape, stride, requires-grad, version,
storage-offset and storage-size field is compared exactly. Native is_leaf
metadata is not exposed by this wire query and is not claimed as observed.
All F32 input/output bit patterns are recorded. NaN payload equality is not a
numerical predicate.

Ten additional actual torch.maximum observations cover lengths 1, 2, 7, 8, 15,
16, 17, 31, 32 and 33, including signed-zero ties, NaNs, payloads and infinities.
Those observations describe the fixed CPU implementation; they do not by
themselves qualify a separately exposed native maximum API.

## Fixed environment and original provenance

`fixed_reference/run.py` takes the original environment JSON and its exact
digest. It discovers the interpreter only through the unchanged original
`common.load_pins(package)["python"]["path"]` and the environment's private
prefix. It holds the original strict-oracle.lock across complete custody
before the child, the actual child and complete custody afterwards.

The child is the real pinned private Python with normal site imports and -B.
`collect.py` calls the complete unchanged original observe.py main function
using its existing three-option CLI. Actual sys.orig_argv, process identity,
interpreter flags, executable path and physical Torch path remain observable.
After all eleven original predicates pass, the same process collects the
optimizer trajectories. No additional process may be spawned from that
collector. The coordinator checks the complete original child receipt and
stdout/stderr, source identities, all case contents and complete custody
before releasing the original lock.

`compare_fixed.py` runs only after that completed fixed-reference report.
It imports no Torch and implements no optimizer numerical substitute. The
target arithmetic executes in the exact newly built HIA native executable.
The host encodes existing wire requests, saves complete request/response
transcripts, decodes actual snapshots and compares them to the captured
reference values. Each native session must finish with exit code zero and no
additional stdout/stderr. Full input bytes are reread after all comparisons.
