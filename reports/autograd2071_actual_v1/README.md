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

## Scope and the running successor gate

This checkpoint qualifies the 64 stated actual-Torch cases on the exact
2071 image. Its independent complete 284-case frozen successor gate is
running in H job `1a2791f3453-10ced-1cf83`; no result is inferred from
that job before its terminal report. The earlier complete local284 result
on main remains separate evidence.

The complete raw archive is being prepared for publication; the report
identities and all actual process receipts above are already retained.
Independent CI and cross-family layout/unified-image gates keep their own
acceptance requirements. Canonical runtime selection and the whole-project
denominators remain unchanged: 2,590 declarations, 688 derivative contracts
and 17 complete subsystems. This finite qualification does not close an
entire PyTorch declaration, derivative contract or subsystem.
