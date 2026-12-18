# Actual dense CPU Adagrad: complete public48 evidence

The actual 3,633-function HIA image passed all 48 frozen cases and 384 cycles.
The unchanged strict reader compared 3,450 snapshots, 41,400 exposed fields,
5,618 F32 words, and 4,842 F64 words with zero differences. Every floating word,
including signed zero, matched exactly; no tolerance was used. The reader also
consumed all 14,723 saved public request/response frames.

## Exact bindings and actual work

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| Full production source | 11,718,419 | de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577 |
| Actual HIA native image | 13,275,136 | 07c9d2edc32331c14549c4ec4c5c02b44c71a826d46455b19319148bc50c6c3a |
| Frozen cases | 81,709 | 1b32514028b7b22f19063b03670c369d013edc878ab2562e85ce57db151af798 |
| Complete fixed reference | 2,713,146 | f3b095467f471966c1ae4c714968720b40803378b82c3d3b4c62d09e88678f68 |
| Original strict comparison | 198,953 | 1e75a49506b7cec4c03bdf02a1a3c92be84ecc3217d4db2078e40a1e095536ae |

The full source gate preserved the complete Saved3595 parent inverse, all
3,593 unrelated original function bodies, and the original RMSprop arithmetic.
It added 38 functions and wrapped two optimizer dispatch/audit functions.
Actual paired job `1a28a93d7d1-774e-6272` compiled the complete source twice:
32 units, 33 compiler/link processes, and 103 products per build. Every product
byte and mode matched between builds. The original four 1,200-second phase
budgets, 3,600-second resource controller, compiler limits, and complete
supervisor were retained. All 42 actual resource samples passed.

The fixed reference is actual PyTorch 2.15.0+cpu, wheel build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; the inventory commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` is a separate identity.
Reference job `1a28a80a33f-774e-61d5` preserved all eleven original oracle
predicates, all 17,467 private-file and 12,567 official-member custody records,
and the complete identical 12,636,109-byte before/after custody documents.
Its original child timeout was 1,200 seconds and the original oracle lock was
released before native comparison. This reference was sampled once.

Native job `1a28a9f081e-774e-6303` executed the actual image through ordinary
stdin/stdout public commands under the original 1,200-second child budget.
All 11 native resource samples passed. Pure comparison job
`1a28aa04afa-774e-6312` then read the full source, both product sets, native
observations, fixed reference, custody, actual streams, and all saved frames.
All nine source/build/reference/native/comparison/archive jobs have successful
authoritative terminals and complete stdout/stderr EOFs in `authority/`.

## What the matrix checks

The frozen 48 cases include the full 32-case cross of F32/F64 parameter dtype,
learning-rate decay, weight decay, initial accumulator, and maximize, plus
16 scalar, matrix, 17-element, empty, added-group, mixed-parameter-dtype,
default-scalar-dtype-switch, and multiple-initial-group cases. All original
cases and all eight normal transitions per case are unchanged.

The public trace checks constructor-eager state, added-group lazy state,
constructor-default accumulator initialization, every option word and override
mask, group membership, all four independent state slots, step and sum values,
versions, None versus defined-zero gradient behavior, ordinary parameter and
gradient identities, and F32/F64 scalar-step selection independent of parameter
dtype. Existing state keeps its dtype when the scalar default changes.
Held public state/gradient Tensor values are read through normal published
handles; no process memory is read.

The saved reader reconstructs each command and every payload byte, including
literal opcode 97, optimizer 71-79, gradient query 91, public dtype 60080/60081,
and complete Tensor metadata/data responses. It independently derives the
operation census from the frozen action plan and replays all native observer
assertions. This detects omitted or reordered operations as well as numeric
differences.

The fixed reference retains 14 Tensor fields. The public API exposes and
compares these 12: dtype, element size, shape, strides, numel, storage byte
extent, storage offset, version, requires_grad, is_leaf, retains_grad, and
complete logical bytes. Reference is_view and storage_hex remain archived.
The legacy 14-field/Owner qualification remains open.

## Complete archive and independent saved replay

`archive/transport.json` binds 130 complete base64 parts. They decode to a
6,229,840-byte XZ (SHA256
`767472d09b2669c1ba216507795911966a35f8835ff0e5c48ab877cc9d7669e5`),
which expands to the exact 123,330,560-byte TAR (SHA256
`17c845d4f48c875309f1c6b90f80b6f1d19fe83bceb2115c3fcf754fd27126a7`).
The archive contains 760 original files, including all 730 complete comparison
inputs. Its 441 blobs deduplicate only identical file bytes; restoration
creates distinct regular files and restores every mode.

The complete source, two build outputs, compiler/linker inputs, frozen source
controllers, public raw frames, all native/reference reports, original
supervised streams, full custody records, fixed interpreter bytes, and the
original comparator are preserved. The entire private reference installation
is not copied; its full original custody records are. Selected original
reports are also available directly in `original/`. The full file index and
saved replay read ledger are provided as lossless gzip/base64, with all
encoded, compressed, and uncompressed identities in
`compressed-metadata.json`.

Primary actually restored all 760 files, verified the XZ integrity and EOF,
every blob, complete TAR, all file modes, and all original identities, then
executed the exact 50,782-byte comparator. An explicit filesystem-only Path
adapter mapped its recorded absolute paths to the fresh restoration; it had
no live-file fallback and changed no comparison or admission check. The reader
made 1,566 complete reads covering all 730 original inputs. The resulting
198,953-byte report was byte-identical to the original. All restored files
remained unchanged. Both audit counters were zero: no process launch and no
Torch import was attempted.

Run this same saved replay from a checkout, with a fresh writable output:

```sh
python3 -I -S -B tests/owned_adagrad3633_public_v1/evidence/actual-v1/replay/replay.py \
  --archive tests/owned_adagrad3633_public_v1/evidence/actual-v1/archive \
  --output /absolute/fresh/adagrad48-replay \
  --host-label independent-review
```

This command verifies saved evidence. It does not execute the archived
compiler, native image, or fixed reference.

## Receipt recovery and history

A transient Primary/runtime reset discarded the original in-session launch SDK
envelopes. The complete authoritative terminal metadata and both durable
streams were read again using the same original nine job identities; those raw
responses are preserved. Original request digests retained in session records
are explicitly labeled as such in `authority/job-index.json`. No original
job was replayed to recover a receipt.

Three earlier launch-unknown identities remain historical UNKNOWN. Their
official exact-digest future fences were reconciled without launching or
signalling anything, and their original output roots were again confirmed
absent. The immutable fence receipts retain
`current_process_quiescence_verified=false` and
`business_effects_reverted=false`. They are preserved in
`historical-unknown/`; neither a later successful build nor these fences
rewrites their historical outcomes.

This evidence qualifies the stated finite dense CPU Adagrad public matrix on
the exact 3,633-function image. It does not transfer to the later combined
3,646-function image, replace any earlier Adam/RMSprop matrix, establish full
torch.set_default_dtype behavior for other factories, cover sparse/complex/
GPU/foreach/fused/differentiable optimizer paths, complete the legacy Owner
gate, or establish a complete PyTorch replacement.
