# Complete 3940 to 3960 SOURCE semantic inverse

This report verifies the complete physical parent and current HIA source populations. It adds no production source changes. The parent is fixed at 52b908cb27bd42928312982387f6b16f38fb5e3e, and the current source publication is d9b366b2e3e14c6db4710030c27ae385fefd6ceb.

## Result

The successful SOURCE computation passed 108,595 mechanical source assertions. The count includes complete header, signature, range, identity, population, body, and inverse checks; it is not a count of native or numerical tests.

- All 64 parent units and all 64 current units are bound by their complete immutable Git/bytes/SHA identities.
- All 3,940 parent core definitions and all 3,960 current core definitions are accounted for exactly once.
- All 3,915 unchanged core function bodies are byte-identical, including their full HIA literal text.
- All 25 replacement bodies equal the model's full original and current bodies. Every complete literal prefix/before/after/suffix edit is applied in both directions against the actual stored bodies.
- All 20 additions are absent from the actual parent and equal the full model/current bodies.
- Every existing core typed ABI is preserved. The 45 replacement/addition ABIs, actual module placements, and provider ordinals match the fixed complete plan.
- All 28 RNG/Owner support function bodies and ABIs are unchanged; both complete support-unit files are unchanged.

The six physical plan parts reconstruct exactly 4,082,905 bytes. No GET was made for the logical plan or parent aggregate.

| Reconstructed aggregate | Bytes | Git identity | SHA256 |
| --- | ---: | --- | --- |
| Complete parent and complete current inverse | 12,949,240 | 0f71788d1e8ff08830607ff7501a30311708c803 | 57c6f82f5d37173390b78842afaad9b675126d27440973e196266aa21a9b2e35 |
| Complete current and complete parent forward | 13,070,319 | 21c85382a85d6e98e88580c5fe9d7fd0a659a64b | 611b4dbf98bfe91db3c6cf91607b2b8c25431b058cef689564eb57a293002dea |

The inverse is assembled from the actual current bodies: the 20 additions are removed, the 25 literal edits are reversed, and the remaining current bodies are retained in the complete original definition order. The entire resulting string equals the parent reconstruction, as well as the fixed original Git, SHA256, and byte identity. The forward reconstruction separately equals the entire actual current string.

## Complete original return

The full 13,443,610-byte SOURCE return is preserved in 18 contiguous ASCII text parts, each at most 750,000 bytes, under complete-result/. complete-result-storage.json provides exact byte and character offsets, all part identities, and the logical full-result identity. Every part was CREATEd once and read back completely before this Ready was sealed. The logical full result was not CREATEd and must not be GET by its computed SHA.

The complete return includes every source-read identity, both 64-unit inventories, all 3,915 unchanged function locations and identities, all 25 complete old/new function texts and literal edits, all 20 complete added bodies, all 28 support records, and the full mechanical check transcript. Source bodies remain strings; HIA integer and floating literal lexemes were not parsed into JavaScript numeric values.

## Source read history

The first SOURCE invocation completed 85 full immutable inputs, then stopped when fetch_blob for current unit11 (1147efa2f451ddd8a18592e9654b39aa9add69e4, 1,176 bytes) returned an UNKNOWN Action failed response. Its complete SDK response, request, Error stack, and successful-read roster are preserved. That invocation remains failed; it is not relabeled successful.

A single ordinary fixed-commit fetch_file read of the same published path then returned the exact expected source. Its entire original response and three identity checks are preserved. The failed blob GET was not retried.

The explicitly separate successful SOURCE02 computation used 86 complete verified strings from SOURCE01 and that fixed-file recovery, then made 46 new physical-source GETs. It made 132 unique complete source callbacks totaling 31,422,846 bytes. Reuse is recorded as reuse, not fresh tool I/O. No original actual/UNKNOWN execution was restarted.

An earlier schema-inspection TypeError, caused by treating the model's function dictionary as an array in a diagnostic print, is also preserved. It made no production change and was separate from the source verifier.

## Replay

The small complete verifier is review.js. Its factory is createUnified3960CompleteParentInversePeer(U, Git), with entry review(input, readRaw, capture). replay.js supplies a standalone replay wrapper using the exact fixed U/G dependencies.

Read replay.js and replay-input.json fully by their Ready pins, then invoke:

```javascript
const replay = new Function(replayRaw +
  '; return replayUnified3960CompleteParentInverse;')();
const raw = await replay(replayInput, readRaw, capture);
```

`readRaw(pin)` must return the complete immutable source string. `capture(label, raw)` must retain the original complete return before expected-result comparison. The wrapper compares the actual 13.44 MB result to the 18 expected parts directly by complete contiguous slices; it never GETs a logical aggregate and does not allocate a redundant joined expected result.

The standalone wrapper was syntax/entry checked. The author executed the complete verifier with real source reads and persisted its original return; no optional second full 31 MB author replay was added. Root can run the wrapper independently. Its expected callback population is 155 complete strings including bootstrap, original verifier inputs, and expected-result parts.

## Scope and authorship

This is an exhaustive literal SOURCE correspondence, typed function ABI, and aggregate inverse check against the published semantic model. It does not establish a new mathematical proof for the replacement algorithms, and it does not execute CPython, HIA, native images, Torch, ELF or stack qualification. The prior 64-unit call-graph work is not reexecuted or relabeled here.

The reviewer previously authored the Cumsum component among these functions; that history is disclosed. This package implements a separate whole-population correspondence verifier and does not claim independent mathematical authorship review of those seven functions.

No production source, workflow, ref, job log, ZIP, payload, GO, START, or old UNKNOWN execution was modified or invoked. Root remains the only ref writer and actual executor.
