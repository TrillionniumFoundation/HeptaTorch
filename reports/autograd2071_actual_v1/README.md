# Actual fixed-Torch qualification of the fresh2071 native application

The complete branching12 and IEEE52 gates pass against an actual private
PyTorch 2.15.0+cpu installation on a freshly compiled HIA2071 application.
Every source, frozen case, mathematical check and actual Torch comparison
runs unchanged from commit `689d10f6c12e7a2a83f095eb41347c4014b7fc0a`.

| Gate | Cases | Backward calls | Native frames |
| --- | ---: | ---: | ---: |
| Shared-leaf branching | 12 | 84 | 798 |
| Half/BFloat16 IEEE patterns | 52 | 208 | 952 |

The branching population includes ranks 5, 17 and 64, sibling and shared
view chains, retained gradients, clearing and rebinding, independent seed
Versions, complete eight-table Owner checks and 108 full transaction rollbacks.
The IEEE population exercises every 16-bit word for each opcode/dtype pair,
sizes around the 32-element vector boundary, strided seeds and the eight
explicit historical refusal migrations. All actual gradient bytes, classes
and Versions agree with Torch. The full 65,536-pattern cases are retained.

## Fresh source and native execution

H build job `1a2791dda0b-10ced-1cf6e` exited 0. The source stages
2019 → 1988 → 2012 → 2043 → 2069 → 2071 match their complete fixed hashes.
All 38 units were compiled anew and linked by the fixed native HIA compiler
and linker; no objects were reused. The generated 7,954,432-byte ELF has SHA256
`3ae131438dd35e6b2bd8d682ec9f604735560368daf945fa39ff79189cd34284`.

H qualification job `1a2791f49a7-10ced-1cf86` authoritatively exited 0,
with finalized durable output, no timeout and both complete empty H streams.
All four supervised phases exited 0 with complete stdout/stderr EOFs,
empty stderr, no forced cleanup and no surviving descendants.
All eight supervised streams and both actual reference stream pairs were
read independently and matched with their retained byte counts and hashes.
The 408 staged source files, all 193 cold-build files and exact external
build inputs remained unchanged.

Branching took 35.766 seconds and IEEE took 51.276 seconds. The separately
executed actual Torch observations are retained in full: 2,578,230 bytes for
branching and 5,355,714 bytes for IEEE, alongside complete native outputs.

## Private reference custody

The actual reference uses PyTorch source revision
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; the IEEE reference additionally
checks actual AVX2 dispatch. The complete official 209,530,490-byte wheel,
all 12,567 immutable wheel members and all 17,482 private installation files
were checked before and after execution. Complete file bytes and modes are
unchanged; the retained before/after inventories have identical SHA256
`1c1ca769d12e7ec6ed26fb14f6c125753dc89d109fc5b3eaea4f2498ffcab28a`.
The original custody checker and original wheel anchor remain unchanged.

## Complete original finite successor regression

The independent H job `1a2791f3453-10ced-1cf83` completed with authoritative
exit 0, durable finalized output and both complete H-stream EOFs. Its original
284 cases ran on the exact freshly built 2071 executable above: 136 leaf and
148 chain cases, including 252 finite inputs, 24 retained refusals and the
eight explicit nonfinite migrations. The complete result contains 1,174
backward calls, 17,428 full 17-image checks, 2,026 transaction rollbacks and
12,362 frames; all 284 cases reclaim their Owners. The original gate inputs,
case order, expected values and assertions remain unchanged. These 284
cases use their frozen original expectations; the separate 64-case group
above uses actual Torch.

The native process took 803.689 seconds, exited 0 with complete stream EOFs,
empty stderr and no forced cleanup. Its complete 161,321-byte native report
has SHA256 `1a751cbbb8f3cc35da16d303c87dcaabe86e5f0cacf92fe121878a72bca0115e`.
All 408 source files, 193 fresh build files and fixed external inputs remained
unchanged throughout. The original earlier local result remains separate.

## Complete raw publication

Commit [`91061dd3`](https://github.com/TrillionniumFoundation/HeptaTorch/commit/91061dd3a0262ff1c6af78cf7d2b07289b7c9d4f)
contains the complete source/build/native/reference archive at
`evidence/autograd2071-complete/complete.tar.xz`, its exact file inventory
and archive receipt. The archive is 21,236,528 bytes, SHA256
`9988df10081686579075bfef9fe6a0fc3f8c23f53248d7d6272b5ba81d3c2879`.
Its 6,842 original files total 235,139,692 bytes. Every one of the 6,843 tar
members was read back completely and compared, including the file inventory.
Complete source, fresh compiler/linker outputs, all native and actual-reference
observations, process streams, private reference inventories and prior launch
reconciliation evidence are retained.

H publisher job `1a2793a3b7f-10ced-1d11e` exited 0 and read back the exact
remote branch commit. Its 18 Git commands and all 36 stdout/stderr streams
(951 bytes) were independently read in full and matched with their recorded
identities. Official GitHub metadata confirms all three exact blob identities
and sizes. Publication used a private object directory and index; the shared
checkout HEAD and index remained unchanged. A second whole remote archive
download is not claimed.

## Qualification scope

The complete checkpoint is 284 original finite successor cases plus 64
actual-Torch cases on this exact 2071 image. Independent CI and the later
unified image keep their separate acceptance records. Canonical runtime
selection and the whole-project targets remain 2,590 declarations, 688
derivative contracts and 17 complete subsystems. The complete-declaration,
complete-derivative and complete-subsystem closure counters remain zero.
