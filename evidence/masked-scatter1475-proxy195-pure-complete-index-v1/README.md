# Complete metadata index for masked-scatter 161 proxy195 independent replay

The complete 11,755,150-byte `complete-evidence-files.json` is now available. Its SHA256 is `1613361978f32d24844ca9ca25cd0ba3ba4ef8310b410cb3236f065d9a0bfb08`, and its actual Git blob is `3f4a44d0db7aaabd7ef4bec1bac8d2e1bf690904`.

The file is the immutable metadata index emitted by the already completed independent replay `1a26fb2a5cc-10ced-13d08`. The existing read-only transport job `1a26fd36b03-10ced-13eac` compressed that exact file into 2,786,000 bytes and 62 base64 parts. Neither job was rerun.

## Complete verification

The local stdlib Python checker validated every original part request, original SDK text, EOF, path, version, size, SHA256, canonical base64 encoding, decoded part SHA256, and continuous offset. It then streamed one complete zlib stream into a new local file. The compressed and restored whole hashes matched the original frozen pins. The exact original identity and nanosecond fields were parsed as Python integers.

The restored mapping contains:

| Boundary | Entries |
| --- | ---: |
| Native files recorded before the final report/census | 38,577 |
| Native `report.json` and `records.json` | 2 |
| External original native H authority | 1 |
| Total | 38,580 |

Every row has exactly `bytes`, `mode`, and `sha256`. All native-root entries have mode 0600; the one external authority has mode 0660. The native report, sealed census, and external authority bind to the previously verified native136c5 identities. The metadata rows describe 2,040,896,790 bytes in total. Their underlying bodies were not retransmitted or reexecuted during this transport step.

The entire mapping re-encodes to the exact original canonical JSON bytes. The local checker exited 0. Its source, frozen inputs, full result, and original local execution SDKs are included.

## Capture and transport history

The tool runtime was replaced during an earlier V8 restoration attempt. No result from that attempt was delivered, and its outcome remains unknown and uncredited. The replacement cause was not provided. The first 48 part-read receipts had already been saved as immutable Git objects. The last 14 original first-read receipts were lost from that transient cache. Four subsequent read-only batches fetched those same existing part files; all recovered original SDKs were immediately saved locally and as immutable Git objects. Two recovery read errors are preserved.

The final whole Git object was actually created. Two direct attempts to fetch that large object returned `Transport closed`; no successful direct whole-object fetch is claimed. Six contiguous UTF-8 chunk objects were each created and completely read back, with every returned character compared to the restored original. Their exact ordered reconstruction manifest is included. No separators are inserted when joining them.

The first ad-hoc local schema inspection used the wrong nesting for the part list and exited 1 before any restoration. Its original output is retained. The final checker uses the actual `files[0].parts` schema. These local inspection and transport errors do not change the already closed native or pure results.

## Scope

The independent replay previously reconstructed all 35 native count fields and 15 shared report fields over the fixed 38,472-case matrix. This increment supplies its formerly pending complete metadata-index body and the associated transport evidence. It adds no new numerical execution, OOM coverage, full-upstream qualification, or default-runtime qualification. Original failures and unknown histories remain unchanged.
