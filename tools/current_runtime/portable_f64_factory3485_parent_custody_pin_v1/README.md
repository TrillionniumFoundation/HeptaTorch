# Explicit parent6107 custody pin reuse

This separate source-only package adapts the original `028f45a1abc691d1b98f9dd5fccb745049dce984` one-pin producer to the complete 6,107-byte original parent custody helper. The adaptation changes only the producer's module-level `BASIS` constant. Every complete producer function remains byte-identical, and the whole original producer is recoverable by one exact inverse span.

The fixed parent is SHA256 `901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917`, Git blob `c4f172192615feb9fa1889816998cc0cf2f681c1`. Its complete `read`, `pin` and `same` functions are checked byte for byte against the previous fixed 10,024-byte subject. The producer still applies its original three reversible edits, retaining all physical reads, identity/mode checks, expected type short circuits and comparison order.

`controls.py` is the complete unchanged original finite control source, 8,650 bytes / SHA256 `39decafeab0f93f26274509ae51340ff371998a4e211ca72988b7c1659bc238d`. The expected population remains 33 positive reads, 29 rejected reads and 4 source mutation rejections. No original test is modified.

Run `prepare.py --expected-inputs-sha256 WHOLE_LOCK --output FRESH` with exact CPython 3.12.16 and `-I -S -B` to reproduce the adapted producer and complete producer inverse. The emitted `derive.py` retains the original CLI `--basis FIXED_PARENT --output FRESH`. Run the unchanged controls with `--producer EMITTED_DERIVE --basis FIXED_PARENT --output FRESH`.

This preserves the prior normal-domain boundary: fixed helpers, ordinary JSON/constant dictionaries and deterministic successful hashing. It does not assert arbitrary Python observational equivalence, identical traceback line positions, monkeypatched or stateful hashes, or resource exceptions specific to the removed redundant hash. No content is cached across read calls.

The package is not integrated into the existing optimized reader and does not alter current source/cold inputs, the existing 8-file candidate, process budgets or numerical populations. Source/finite-control evidence supplies no full binding, performance, pair, profile, compiler, native, Torch or numerical qualification.
