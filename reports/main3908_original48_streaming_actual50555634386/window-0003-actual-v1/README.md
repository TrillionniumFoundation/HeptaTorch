# Fixed1071 window3 complete actual original-byte receipt

The only actual call was g2:171, under Root authorization 33bd17029fb365557c5843f38dd70d023301792e and the unchanged reviewed49af wrapper. It finished PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY. No actual call was retried and no archive, old window, native or Torch execution was performed.

All149 new original parts705..853 were decoded once, saved as canonical base64 and immediately read back in full. The original executor then finished wholefiles688..813 (126). File688 joined the previously saved W2 part704 with new705..711; the complete prior index and the actual whole688 receipt are retained. The payload IO records exactly one prior-index read and one saved704 base64 read, with no new publication of part704. File814 is incomplete and is not counted: only its part853 is saved for W4.

Both new-part bytes and completed whole-file bytes total17,361,068: the earlier675,000-byte part704 enters the completed files, while the new675,000-byte part853 remains deferred. Window3 adds no case-priority files. This is a complete byte receipt, not numerical qualification or full1071 collection completion.

The complete original delivery has272 chunks /151 streams, encoded2,378,224 characters, raw17,589,218 bytes including index and proof,129 file references including metadata, and19,681,596 referenced whole-file bytes including metadata. All original4MiB/64MiB/256/675k/1MiB limits remain unchanged. The old16MiB/global failure remains false and is not reclassified.

All604 payload IO events are retained:427 publications and177 full reads. Publications comprise405 direct remote-readback completions and22 full-readback reuses; the IO/terminal closing publications are separately retained. All429 actual publication states are complete locator-only with raw caches released. The outer additionally records25 complete input/source/prior-index reads.

The metadata-only ledger preserves the original W2 ledger via46 explicit coordinate edits and full inverse restoration. Its2,616 checks passed and did not read raw parts or decode any stream. It includes the508 unsafe integer lexemes in the full original index using the original lossless parser, plus complete physical metadata and the incoming/outgoing part evidence. Whole-file completion and transport hash proofs are retained in the original receipts, not inferred from a green CI status.

Replay the ledger with the complete ledger-input pin map and original2494-byte identity /2852-byte lossless JSON sources referenced by Ready. Evaluate only ledger-source.js, then compare the complete JSON.stringify(result,null,2)+'\n' to ledger-complete-result.json. The full generator and derivation can independently restore the exact W2 source. Do not invoke the actual wrapper or original decoder to repeat this review.

Root remains the sole ref publisher. Window4 has not started. Full original1071/native/application numerical qualification remains pending.
