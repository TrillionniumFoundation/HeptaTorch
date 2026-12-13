# Shared native F32/F64 arithmetic

This complete HIA image supports same-dtype F32 and F64 tensor `add`, `sub`,
`mul` and true division together. The outer F32 division fallback now routes
through the complete F64 division runtime. Every numerical body is unchanged;
the composer proves full byte inverses to both standalone parents.

## Actual candidate and checks

| Item | Result |
| --- | --- |
| HIA functions / fresh objects | 1,551 / 29 |
| Source SHA-256 | `86e37c61e7fe41bc9b077451033c50aade28ecdd2e79231846ac67ac61f2f261` |
| Native ELF SHA-256 | `1c7f0db44579c3575b616d613c626fe72321b694294b612aac2c307ec1b9d68f` |
| Native ELF bytes | 6,332,416 |
| Cold builds | Two independently executed complete builds; every object and the ELF identical |
| Full arithmetic populations | 2,168 cases / 4,184 calls / 36,656 result words |
| Actual execution and complete replay | 12,992 frames / 12,856 complete Owner observations |
| Actual Torch comparison | All eleven output fields equal the fixed official 2.15.0+cpu, AVX2, single-thread reference |
| Original refusal/view/resource controls | 66 refused transactions, 10 retained-root calls, two real allocation failures and two later small recoveries in the same processes |
| Mixed-dtype dispatch coexistence | Eight alternating F32/F64 operations in one transaction; two late wrong-dtype transactions roll back completely |
| Control replay | 183 frames / 212 complete Owner observations |
| Independent reader controls | 24 build-record corruptions and 25 output-snapshot corruptions rejected |

| Unchanged input family | Cases | Calls | Result words |
| --- | ---: | ---: | ---: |
| F32 add/sub/mul | 496 | 1,488 | 8,742 |
| F64 add/sub/mul | 512 | 1,536 | 11,814 |
| F32 true division | 572 | 572 | 7,538 |
| F64 true division | 588 | 588 | 8,562 |

The standalone parents' numerical test functions, populations and reference
readers are imported unchanged from SHA-pinned full files. All four families
execute the same actual ELF. Replaying each original traffic stream includes
input immutability, physical layout, independent output Storage/Version,
release order, complete Owner bytes, process exit and both output EOFs.

The division matrices include signed zeros, subnormals, overflow, infinities
and quiet/signaling NaN payloads. The add/sub/mul reference populations remain
finite. F64 binary reference records include the complete per-call input
snapshots; the other three retain initial snapshots and producer checks of
per-call immutability. This distinction remains explicit in the readers.

## Reproduce

Use the [fixed portable toolchain](../rankn_toolchain/README.md), CPython3.12
and new output directories:

```sh
python3 -I -S -B tools/current_runtime/rankn_float_arithmetic_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker --output /tmp/arithmetic-cold

python3 -I -S -B tests/rankn_float_arithmetic_v1/qualify.py \
  --family f32_binary --binary /tmp/arithmetic-cold/native/heptatorch \
  --build-report /tmp/arithmetic-cold/native/build.json --output /tmp/arithmetic-f32
```

Repeat the unchanged populations with `f64_binary`, `f32_div`, and `f64_div`.
`controls.py` executes both original division controls and the shared mixed
transactions. Its `--replay` mode consumes every recorded frame and Owner.
`compare_reference.py` independently joins complete native replay with each
original actual-Torch reader. `check_build.py` binds the complete source,
manifest, tools, compiler streams, linker request, objects and image;
`test_build.py` checks malformed retained records.

Optional `--f32-parent` and `--f64-parent` build arguments accept only the entire
SHA-pinned binary1525 and binary1539 source aggregates. These inputs skip the
expensive ancestor reconstruction while preserving complete source identity
and actual fresh object compilation. They do not permit object reuse.

## Complete retained records

The [qualification summary](evidence/qualification.json) and
[archive manifest](evidence/archive.json) bind 38,815 originals,
177,137,220 uncompressed bytes in 16 exact archive parts.
Both cold builds, all native streams/Owners, all four fresh Torch references,
control/reader results, the source snapshot and both parent aggregates are
included. The official wheel remains an explicitly identified external input.

```sh
python3 -I -S -B tools/restore_retained_records.py \
  --manifest tools/current_runtime/rankn_float_arithmetic_v1/evidence/archive.json \
  --output /tmp/arithmetic-records
```

Restoration verifies every part, member, mode and physical readback. It never
executes an archive member. The complete restored F64 division comparison passed.
The first relocated comparison correctly exposed an overly strict absolute-path
equality in the new adapter; the original failure, old reader and corrected
replay remain retained. Only the `report_path` locator may differ; all source,
build, image, process, data and hash fields remain exact. Native/replay paths are below `records/` in the
restored directory. A restored build is evidence of the original compilation,
not a second compilation; the cold-pair reader preserves that distinction.

## Scope remaining open

This is the inherited bounded CPU, rank0–64, same-dtype tensor/tensor API.
The fixed alpha is one. General promotion/scalars/alpha, out/in-place variants,
GPU, autograd, original35/F64 admission, canonical promotion and complete
PyTorch declarations/systems remain separate open work. The canonical runtime
and the fixed full-contract closure counts remain unchanged.
