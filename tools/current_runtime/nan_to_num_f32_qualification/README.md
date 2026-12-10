# Strict NanToNum F32 qualification

This directory contains a new fixed corpus and complete execution/replay gates for
native wire operation 65557 and graph operation 78. It initially grants no native
qualification. A final candidate must pass complete source-to-original800 admission,
two physically independent cold builds, every native gate, and the complete pure
reader on the exact same executable. No earlier operator or image PASS transfers.

## Inputs fixed before native observations

The 9,872 main cases include 4,936 first backwards and 7,376 direct-leaf cases.
The corpus covers ranks 0 through 4, all eight argument-presence masks, 34 complete
F64 replacement words for each parameter under every presence mask, scalar
input/seed special-value cross products, vector tails, every axis order of the
selected rank2-4 shapes, transposed and gapped views, singleton strides, broadcast
and overlapping views, offsets, empty shapes, and independent seed layouts.

The 204 explicit refusal inputs cover all six non-F32 scope boundaries, every
illegal presence bit, combined invalid masks, and every bit of the reserved word.
These are explicit wire or bounded-scope refusals, not claims that PyTorch rejects
its supported non-F32 operations. Public F64 is dtype4. Private dtype3 is a real
rank-zero scalar created through the canonical opcode114/107 path; it is never
sent through the unsupported public dtype3 factory or view expansion.

The 43 lifecycle cases include saved-input mutation and same-view refresh, old
saved-version refusal after refresh, unsaved-output mutation, repeat backward,
retained/public gradient aliasing, release order, default saved-free protocols29
and58, valid-prefix transaction rollback, duplicate release, and complete cleanup.
Separate forward and backward OS allocation-pressure tests require a real native
status3 refusal, complete raw Owner rollback, restoration of the original OS limit,
and successful numeric recovery. They are not mocked allocation failures.

## Exact observations and custody

The producer compares all physical and logical F32 words, shape, stride, offset,
Storage and Version metadata, actual leaf and retained gradients, aliases and
lifetime counts. It audits the complete Owner at every matrix phase. Signed zero,
NaN classification and infinity signs are exact; finite comparisons retain the
original relative2e-6/absolute2e-7 bounds. NaN payload identity is not claimed.

The fixed oracle and official installed wheel are checked before and after actual
execution with all11 original provenance checks and all12,567 installed members.
All helper and candidate sources are captured in full. The pure reader executes
neither Torch nor native programs, consumes every request, response and physical
Owner, recomputes source/cold/wheel custody, and replays the original main,
refusal, lifecycle and resource predicates. It reuses the original numeric
comparators and does not claim an independent reimplementation of all predicates.

The framework derivation records complete byte inverses of all12 adapted GLU
framework files. The NanToNum operator observers and corpus are explicitly new;
their numeric qualification is not inherited from GLU. Source controls reject
whole-file, corpus, denominator and derivation mutations.

## Scope

The component basis is corrected nan_to_num_f32_v4, whose HIA is identical to v3.
Final qualification is intended for the separately sealed combined source that
also contains the PReLU ABI correction. No final source contract is fabricated
before its actual complete source admission. This is bounded CPU F32 forward and
first-derivative validation. The oracle commit and the larger project's target
commit are recorded separately; full commit equivalence, higher derivatives,
other dtypes/backends, and a complete PyTorch replacement are not claimed.
