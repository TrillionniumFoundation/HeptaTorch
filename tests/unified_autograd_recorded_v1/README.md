# Recorded-reference gate for unified autograd

This test executes the original 2077 native case population against a separately
identified, freshly built HIA executable. It preserves the original numerical,
Tensor/Storage/Version, release and complete-Owner rollback predicates.
The expected Torch observations are fixed historical inputs:
**`actual_torch_executed=false`**. This command does not install or execute Torch.

## Reference provenance and unchanged tests

The reference capture comes from
[Actions run 49476072020, attempt 1](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49476072020),
at commit
[`89917308c0df1b0de215e500de9d4cfbadfd5d58`](https://github.com/TrillionniumFoundation/HeptaTorch/tree/89917308c0df1b0de215e500de9d4cfbadfd5d58),
workflow `.github/workflows/typed-chain2077-add-layout-native.yml`.
The historical capture records actual Torch `2.15.0+cpu` execution.
Its complete 30 JSONL rows have 1,352,589 bytes and SHA-256
`4779d441a1e21d23f2a27d3641814262f525d2fd7a710386406f2a250b561a09`.

The 25 original test/reader/support source files and their manifest already
exist at `tools/ci/typed_view_chain218_2077_add_v1`; this module reuses that
directory. The manifest is 6,826 bytes with SHA-256
`93cb78902995a9bd15c3f67760cac8f310385b6f73c10bae7e268bd10d299e64`.
Every listed source is verified before import, and the unchanged original
source-census reader checks the whole package. No original test source or
admission predicate is edited.

`recorded_reference/` preserves all 23 recovered reference files byte for
byte: the complete observations, observer ledger, capture/custody reports,
five staged producer sources, four process receipts with complete stdout and
stderr, and the installation reports before and after capture.
`fixture-lock.json` binds each file by size, SHA-256 and Git blob identity,
records the original run and recovery carrier, and is itself pinned by the
adapter. The current reference directory must have exactly that file census.
Historical receipt paths and timestamps remain unchanged; they are not
claims about the current machine.

## Reproduce on a new native build

Keep the complete output of a cold build, including its `build.json`,
`runtime.hepta`, manifest, fixed tools, object/source/stderr triples and
link request. Every input listed by `build.json` must still be available.
Choose a new output directory:

```sh
python3 -I -S -B tests/unified_autograd_recorded_v1/run.py \
  --binary /absolute/new-build/native/heptatorch \
  --expected-source-sha FULL_SOURCE_SHA256 \
  --expected-native-sha FULL_ELF_SHA256 \
  --output /absolute/new-recorded-gate
```

The source and ELF hashes are required independent declarations. The adapter
reads and checks their actual complete bodies, the successful cold-build
report, every declared input, every freshly compiled object and its process
streams, and the complete linker request/output. It accepts the actual
partition count of the new program and never substitutes the old 2077
source/ELF identities. The original artifact-admission function, which binds
the historical 2077 executable and 38 objects, is deliberately not called.
The report records `historical2077_artifact_admission_reused=false`.

Optional `--qualification-source` and `--reference-root` arguments relocate
the same fixed files; they do not relax their identities. No network access or
third-party Python packages are needed during the gate. The native child,
not Python, performs the tensor and backward operations.

## Population and comparison boundary

| Population | Children | Check |
|---|---:|---|
| Supported finite lifetimes | 26 | Unchanged original comparisons against recorded Torch, including values, all original snapshot fields, alias/Version relations and release lifecycle |
| Native domain refusals | 4 | Unchanged complete-Owner rollback predicates |
| Native controls | 14 | Overflow, depth nine, empty parent, nonfinite seeds and incompatible shape, with unchanged complete-Owner rollback predicates |

All 30 historical Torch rows are parsed, hashed against their observer ledger
and checked for their complete recipes, ordered checkpoints and seventeen-field
snapshots: 536 checkpoints, 1,874 snapshots and 31,858 fields.
The four domain rows are observations of Torch behavior; the native runtime
intentionally refuses those geometries. Their native refusal is not described
as a Torch refusal. The fourteen native controls have no fresh Torch oracle.

Each run launches 44 fresh native children. Full case reports and raw transport
records are written under the requested output directory, followed by
`report.json`. Inputs are read through EOF and rechecked after execution.
A successful run reports `PASS_NEW_NATIVE_44_AGAINST_RECORDED_TORCH30`.

## Reviewed local result

`local-validation.json` records an actual run of this packaged adapter on
the 2,166-function executable:

- Source SHA-256: `0963269a41c157049db9e834388b0923168bb268f20ffde23b5de195d736285e`.
- ELF SHA-256: `3cb3caa28ed7941cceef528e494bde508df1726bca38ad50c0675a5b31c7ed7b`.
- 39 fresh objects, 40 compiler/linker processes.
- 44 children passed: 26 supported, four domain refusals and fourteen controls.
- 736 frames, 2,554 Owner records and 688 native snapshots; every child exited zero.

This is a new native regression against recorded actual Torch observations.
The current private Torch installation is not reverified, and no fresh Torch
execution or transfer of historical artifact qualification is asserted.
Family-isolation transactions, mixed-family graph interoperability, new layout
opcodes, general autograd and full PyTorch compatibility require their own
gates.

