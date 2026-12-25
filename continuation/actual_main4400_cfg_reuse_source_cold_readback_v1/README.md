# Fixed main4400 capture reader: real target bound, capture pending

This package binds a new evidence reader to the real activation supplied by the root agent. It contains source and metadata only. The actual reader, its factory and its actual capture entry have each been called zero times. No capture identity or successful result has been invented.

## Fixed execution

- Repository: `TrillionniumFoundation/HeptaTorch`.
- Branch: `refs/heads/hia/continuation-20261215`.
- Head: `a7f2ce0678b4d84620dce9fc6a1f9adfb6e80918`; tree: `8282401d2efd20f4a429708708f98bc392afad39`.
- Run: `51844703399`; job: `160283331687`; attempt: `1`; event: `push`.
- Workflow: `.github/workflows/hia-main4396-observing-source-two-cold.yml`.
- Workflow name: `Exact BN NLL Gather Affine main4400 SOURCE and two64-object cold builds`.
- Job name: `main4396-source-cold`.
- Root supplied the activation metadata with status queued. This author made no Actions query. The value records the binding observation, not a subsequent live status.

The final execution authorities are the actual c831 workflow, 44061 W, f0e2 preflight, 3017 Outer, 612d Q / 4d8f QI, a4c M / fb4f MI and f196 Batch / 0fcc BI. Every authority is bound by complete path and three identities in the input and derivation.

## Complete artifacts

| Role | File | Git blob | Bytes | SHA256 |
|---|---|---|---:|---|
| Actual reader | `read_capture.js` | `2e0126b3f863b156786e47c2ea0eb34a7424da75` | 34678 | `9672da56fc387eb34be585d44222805dd061663138efa5f0649887380d6aae41` |
| Fixed input; capture pending | `input-pending-capture.json` | `a8ffb841112d9905ba8033895de4cc7af92f67c2` | 15981 | `c80ca45c45814755d36a6f8ce53cfbb9dc96cb5730d1af6aa0c69378d0b73ec0` |
| Actual capture entry; not invoked | `read_actual_capture.js` | `696f763169da67af45dcc5d47dc51ee129edd913` | 2352 | `2d973cca373eddb05ba064914adc33c5e5760a51f81e09da182104cdc1c6d6e9` |
| Complete source/input derivation | `complete-bound-source-derivation.json` | `626e66dc32f85b596cbdfd2ac9975f1aa9ad5287` | 49050 | `8447045fc0a0371b24d27ab0ff8592942e0aceaa3da077920688910cb717e38a` |
| Static reviewer | `review_bound_interface.js` | `989df3a894317197c8f60496c5725a5ce71efbee` | 12631 | `797d5f3d5661941638f0acc6540f5dec68fab998fda10d4c7d84961fad86c5d8` |
| Sealed static finding | `static-binding-review.json` | `f76e4a9ab17d0d139dd98b9b3cc82aae8428010a` | 8863 | `56f90f1ebc1f7c0cd09c0bc0e669175f3e1161e239cde726be933334bd244bb7` |
| Static-only review entry | `review_static_entry.js` | `da222996f4c6980b465a36b1f1ccbd8c825d2459` | 1642 | `125c0f080cf9146a63ac14582aa0ec5212cffebcdf6287a4e4e359e7c8b9ae93` |

## Interfaces and first-use gate

The actual entry is:

```javascript
Function(actualEntryRaw)()(IO, H, capturePin)
```

The caller must supply a new immutable completed `capture.json` descriptor with complete path, Git blob SHA, byte length and SHA256. Its path must contain this exact head and job. The entry rejects an absent or malformed descriptor before any I/O. The reader then verifies the complete capture's run, job, head, attempt, repository and workflow fields. Root alone will collect and seal that capture after completion; no Actions, log or artifact fallback exists.

The input remains `capture: null` and `actual_execution_claimed: false`. Passing the separate capture pin does not rewrite the sealed input or silently choose a different job.

The result retains all four original keys:

```javascript
{ finding, getWhole, getJSON, getCompleteColdReport }
```

The accessors expose complete decoded original bodies and the complete cold report when present. An INDEX record is only an identity/size record. MISSING, NOT_EMITTED and incomplete transport remain distinct from complete UTF8 or binary bodies. Missing evidence does not prove that an execution stage was never reached.

The optional static-only review entry is a different file:

```javascript
Function(staticReviewEntryRaw)()(IO, H)
```

It reads fixed source/metadata and compares its complete new finding to the sealed static finding. It never invokes the actual capture entry, actual reader factory, any actual reader or a decoder. This author invoked the new static reviewer once; the newly written static entry has not been invoked.

## Source and input derivation

The reader retains the original complete evidence decoder and physical transport checks. The new complete derivation records nine unique source literal replacements against the exact old main4397 donor body and eighteen complete input field operations: twelve replacements and six additions. Forward application produces the complete new file/input; reverse application produces the complete original files. Eleven original pure helper bodies remain byte-identical.

The canonical new `read_capture.js` is explicitly the same body as the previously sealed new4400 draft, with a declared immutable path alias. No old actual capture, old actual entry or old CLOSED readback was used.

The whole final W, QI, MI, BI, FI, Q, M, Outer, preflight, workflow and three original decoder sources were read for this static binding review. The complete inventory is in `static-binding-review.json`. Its scope is 244 assertions / 20 whole files / 2391938 bytes; it is not a review of all 1,070 runtime bodies.

## Preserved execution and evidence boundaries

- Complete ordered 536 roles, 209 priorities and 25 required whole evidence roles.
- Original shared 2 MiB console and per-file emission bounds.
- All sixteen phases and nine Batch stages; Batch run/read remain 600 seconds.
- Run envelope 11,524 seconds, independent read 600 seconds, controller 12,424 seconds; execution step 211 minutes, total steps 247 minutes, job 249 minutes, shell 12,514 seconds and kill-after 30 seconds.
- All fourteen original builder limits, two actual 64-object cold runs, 65 tool processes and 68 products remain the execution contract.
- Original report gates remain distinct: M's initial P.put readback 32 MiB, Q/Outer report 64 MiB, compressed complete-report P.put 32 MiB, complete report decode 64 MiB and output tree 1 GiB.
- The final source profile is `main64-bn-nll-gather-affine-source-v1`; the observing profile is `main64-bn-nll-gather-affine-observing-source-v1`.
- The fixed source census is 4,400 functions / 44,503 blocks / 207,236 instructions / 64 units / 24,044 external calls. These are the bound source census, not newly observed machine-code results.
- Strict integer/BigInt-aware evidence decoding is retained. Unsafe integer tokens are not rounded into ordinary JavaScript numbers.
- Original saved-report and independent stopped-read statuses remain separate. No cache hit/miss numbers or internal stage durations are fabricated.
- The CFG and Pool helpers are explicit pinned authorities. The sole module loader only attaches Pool when the recognized lexical context is present.

## Pending actual evidence

No new terminal, archive, report body, process stream, object, layout, native image or actual duration is read in this package. Capture, complete required evidence, physical/source readback, compiler/linker results, two-cold comparison, stack/frame evidence and timing fit remain pending until the new completed capture is supplied and the new actual reader is invoked under root's control. The interface does not transfer any main4397, numerical, CPU installation or full-PyTorch acceptance qualification to this run.

## Authorship

source33_branch_recovery authored this reader, the current SOURCE producer and Pool helper, and earlier Q/Outer/YAML lineage. This is an author static review. The current held-authored execution cascade has a separate limited interface peer; that does not make this reader review independent. A later limited peer may be appended without changing these execution pins.

No refs were written and no Actions/log/artifact requests, Python, SOURCE, native code, fixtures or old CLOSED entries were executed.
