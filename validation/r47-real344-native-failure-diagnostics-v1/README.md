# Original real344 native failures and exact diagnostics

Both original native tests completed with **120 matched and 224 mismatched cases out of 344**. Their terminal result remains `FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES`. The canonical execution took 474.59354945097584 seconds; the matching execution took 631.8271898829844 seconds. Both used the original 1,200-second, 4-GiB gate and exited 1 because of numerical/API differences, with no timeout or cleanup failure.

The executions used native image `82b33d85b2a0803c0cb61e197baaa53011b2730212b184973f1804a85b149aa5` (16,748,544 bytes), built from frozen 7f855 source with the recorded edd1 client overlay. Each completed all three original batches and six child processes, including native Owner validation and whole wire replay. These complete process checks do not change the failed parity result.

## Exact failure population

The complete original 344 case IDs were checked against the frozen case population. All 224 low-rank cases failed at `to()` with native status 7; all 120 high-rank cases matched. Canonical and matching observations and differences have identical whole-file identities. Neither the case population, strict comparer nor fixed reference was changed.

Case 36 is bound to frame 17, zero-based ordinal 16, through its unique request container. The full 112-byte request contains opcode 60018; the paired full 48-byte response contains status 7. The response bytes occur elsewhere, so pairing uses the request ordinal. Complete container hex, body hex, offsets and identities are in `canonical/frame17/REPORT.json`.

## Included original material

`canonical/archive/` contains a single lossless zlib stream split into four base64 text files. It decodes to 43,914,576 bytes and retains all 28 original logical records: the complete canonical report, observations, differences, all-case classification, original controls, process records and examples. The 28 unmodified payloads total 40,648,234 bytes.

`matching/OPERATOR_RECORDS.json` retains all 17 original operator records as exact UTF-8 strings. `matching/full-report/` separately retains the complete 3,301,719-byte native report in lossless base64/zlib form, plus its actual archive-control execution, exact command and complete output. The transport reader completed in 4.590106034011114 seconds; it did not rerun the native test.

Readable classification, first-difference and frame-17 records are included alongside the archives. Original 64-bit integer fields remain in the original text; publishing did not parse and regenerate these records.

## Independent root review

The root read every included Git blob in full and checked its Git SHA-1, SHA-256 and byte count. The root's actual read-only control in `root/` decoded and checked the complete canonical archive, all 344 observations and IDs, all 224 differences, and both sets of 17 original operator records. It completed exit 0 in 0.23524045199155807 seconds, with a 2-GiB POSIX address-space limit. It performed no compiler, linker or native execution.

The matching report arrived after that root control. Its complete compressed bytes were independently checked by the root; its original archive control verifies exact decompression, all report counts, three batches and six children. This package preserves those distinct review scopes.

## Remaining execution

The raw Owner heaps and four full wire streams per batch remain in the original host artifacts, with their paths and identities in the reports. They are not copied into this diagnostic package; the full collector is still pending.

The public 60018 bridge and low-F16 Owner correction were developed after these failures. Their bounded-model checks do not change these native results. The combined new source must pass its own source gate, original 65-process cold build, and both original 344-case native tests. Full PyTorch parity remains open.
