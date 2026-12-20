# Fixed1071 window 6: source-only pending preparation

This package prepares window 6 of the original receiver run 50555634386. It does not receive the original Actions log, decode any original payload, create an actual START, or modify a repository ref.

The complete previous actual window is published at `33b2da31c4a9cf633de90f5de27640a1c040bc4f`. Its Ready is `aaf8e40d5591073150c96f40e39e579bd3226d99`; its terminal is `610b9fa6e2f34fc5fd86e17d01c3ec5dad2f4eac`. All eleven incoming index records 882–892 were read in full and bound to that Ready, terminal, original START, and fixed plan. Their raw payloads were not read.

## Exact planned scope

| Item | Fixed scope |
| --- | --- |
| Expected original job | 155998393410 |
| New arbitrary-byte parts | 893–928, 36 parts |
| Prepared data chunks | 207 |
| Prepared data encoded characters | 3,049,620 |
| Prepared index plus data encoded characters | 3,057,356 |
| New raw part bytes | 18,803,767 |
| Whole-file reference bytes | 30,344,335 |
| Referenced original files | 818–827, ten files |
| Files eligible to finish after actual reception | 818–826, nine whole files |
| Required earlier intervals | 882–892, eleven W5 indexes |
| Deferred file | 827 |
| Outgoing intervals saved for the next window | 910–928, nineteen intervals |
| All intervals needed for file 827 | 910–935, twenty-six intervals |

File 827 is `applications/step16x2/historical-reference/f64step16/restored/complete-originals.json`, 16,940,568 bytes, SHA256 `6e011429ef9327eec0cd7860d8e113675f0656eef76b237e2f80055da82ae41b`. Its original 16 MiB predicate remains false. The unchanged receiver verifies individual intervals and uses incremental whole-file hashing; it does not allocate this whole file as one buffer. W6 cannot complete file 827.

The prepared data-log identity is 3,191,023 bytes / `a31fa4dbed79e98447e801e209b8641fd923a6a7671a2dffaa48ba120c22f121`. This is a fixed prepared source identity, not a receipt for the original Actions log.

## Missing actual inputs

The four W6 official roles—run, jobs, artifacts, and log—are explicitly null. Root owns the first complete retrieval of the original job log. Neither the pending host input nor the future input template contains an execution START. The future template carries only the eleven already-published prior index locators. It cannot be used as a completed actual input.

The profile `a636b0411235bbf580bd80773c77b1f3bfa35af4`, loader `62cd382bc8ecc14f78ff9cefc76409fb210bf909`, executor `692373aa4bd18d7c3156b38dd8482a4374181078`, and all twelve production host source pins remain unchanged. Original 675,000-byte parts, 900,000-character canonical base64, 1 MiB compressed streams, 16 KiB chunks, 4 MiB encoded windows, 64 MiB window byte limits, 256 file references, and 16 MiB log limit are preserved.

## Completed source verification

The W5-to-W6 pending program has seventeen exact source edits; the pending host has five explicit field edits; the preparation input has three field edits. Their complete before and after text and full inverses are retained.

The source-only execution completed the original 18,443 plan checks and 68 preparation checks, with 23 complete source/metadata reads and zero actual state callbacks. The derivation has 151 checks; the independent boundary review has 368 checks. Five meaningful early-refusal cases produced ten checks and zero source, log, or payload reads. They reject inherited official pins, a missing official role, a populated pending prior list, an injected START, and a wrong window.

The first remote source replay read 53 complete immutable objects totaling 6,484,843 bytes. All generation, pending output, boundary review, and control outputs matched their complete frozen expected bytes. Its 111 audit checks are now returned in stable sorted order, preserving all labels and duplicates. The full unsorted output, stable output, exact single-expression source edit, and complete permutation are retained; the request-order read roster is unchanged. The corrected stable wrapper was also executed against the same complete verified input bodies and produced the exact stable result.

## Preserved preparation failures

An unpublished first draft omitted a closing quote in an error-label string. JavaScript compilation rejected it before calling the pending loader. The complete failed generator, generated source, derivation, original error, and one-character correction are retained. No original data reception occurred.

Three source-only tool calls were interrupted before dispatch by incoming collaboration messages. They performed no reads, mutations, or decoder work and were subsequently submitted as complete source operations.

No actual W6 qualification, full application qualification, native execution, or Torch execution is claimed. Actual reception requires complete original official records and a separate Root GO.
