# Fixed eleven-case Torch 2.15 comparison

This package retains the complete finite comparison for the nine Python transport
functions neg, relu, sqrt, exp, log, sigmoid, tanh, clone, and matmul.
It changes no runtime, binding, source33 callback, or default selection.

The matrix was frozen before the actual runs (16,064 bytes, SHA-256
77d27a56a1e82b7a797c59d8b1a10cef44cbb6adb94ea9513db0f8d6bf06876a).
It contains seven F32 unary cases, F32/F64 transpose-clone cases, and F32/F64
matrix multiplication cases. The original analytic expectations and tolerances
are unchanged.

## Actual results and a retained difference

The 7cf5f7b0... HIA executable passed all 11 cases, with 423 checks and 402 complete
request/response frames. The separate fixed Torch 2.15.0+cpu execution passed
all 11 cases and 412 checks. Its Git version is
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e.

The complete comparison covers 46 observations and 224 elements. Of these,
43 observations are byte-identical. The remaining three are F32 tanh forward,
the same forward value after backward, and its input gradient: maximum absolute
differences are respectively 2.9802322387695312e-8, 2.9802322387695312e-8, and
1.1920928955078125e-7. These satisfy the original frozen relative 4e-6 and
absolute 2e-7 tolerances. Clone and matmul keep their exact comparisons.

One additional layout difference is explicitly preserved: the retained
output.grad of the F64 transpose-clone has native strides [1, 3] and Torch
strides [2, 1]. Its values, shape, requires-grad flag, and leaf flag agree.
The frozen matrix constrains the clone output's preserve-format layout, which
agrees, but does not constrain this retained-gradient layout. Therefore the
finite declared assertions pass; full layout parity is **not** qualified.
The recovered comparison.json records the complete observations.

## Original custody and failed setup

The transport archive contains all 56 collector originals (416,034 logical
bytes), including original sources, launch requests, raw tool receipts, complete
H file reads, both setup attempts, comparison records, and the local-copy recovery
ledger. The embedded native packet independently restores its 90 originals
(549,823 logical bytes). Together these are 146 files / 965,857 logical bytes.

The first setup failed before any oracle child ran because the historical
strict-oracle lock did not exist. Its authoritative exit 1, 90-byte stderr,
zero-byte stdout, exact launch source, and four actual H files remain unchanged.
The successor creates and uses the explicitly authorized **finite-comparison**
lock /var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock. That lock's physical
identity is recorded; it is not the original35 strict lock.

The successful Torch execution took 3.269982657 seconds and ended with exit 0,
both stream EOFs, and zero stderr. All twelve selected H originals were downloaded
in full and checked against their remote metadata. The installed interpreter,
Torch module, extension, and version file were measured before and after; this
does not qualify the complete installed-distribution population or the old
strict original35 provenance contract.

A local ENOSPC interrupted one copy after the complete H response had already
been cached. The zero-length local file and its correction from that same full
response are recorded. No Torch run was repeated to replace that observation.

## Portable full-record verification

Run with a new output directory:

    python3 -I -S -B tools/current_runtime/functional_nine_v1/torch215_comparison_v1/verify.py --output /tmp/nine-torch215-new-recovery

The standard-library reader checks every transport byte, tar member, manifest
entry, logical file byte and mode; verifies the two authoritative setup outcomes
and all complete H file readbacks; restores the embedded native records; replays
the original encoders, parsers and finite assertions against all 402 frames; then
re-runs the exact native/Torch comparator and requires its complete 27,944-byte
result to equal SHA-256
ccf2e76ad33137a6b5a1369b197e1c7e9f59a5e6878776e2013fbdd0311e2f62.

It launches neither a native tensor executable nor Torch. The independent
record-verification execution included here completed in 0.669852519 seconds,
exit 0, both EOFs, and zero stderr. The complete reports and control streams
are under evidence/.

Source33, original35, default runtime selection, global ownership, complete
installed-distribution qualification, full layout parity, and full PyTorch
replacement remain unqualified.
