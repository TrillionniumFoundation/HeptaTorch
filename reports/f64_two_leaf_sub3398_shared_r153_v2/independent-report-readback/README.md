# Complete sub36 report readback

The exact 8773 source and feed native image remain bound to the complete original 36-case reports. The read-only checker preserves all 114 actual reference events, 108 backward calls, 6,987 frames, 19,275 Owner reads, 1,280 mapping reads, 1,486 full observations and 657,048 descriptor words. All typed JSON values agree except the four declared execution-mode fields. All 72 individual report byte strings are independently reconstructed and matched to their full original manifest hashes.

The three complete compressed files are restored from 19 immutable chunks, including every offset, version, chunk hash, whole gzip hash and physical EOF. Python retains all 906,691 integer values, including 7,822 larger than the binary64 exact-integer limit. No runtime, Torch collector or original replay engine is executed by these readers. The failed read responses and rejection of incomplete input are preserved.

The full 3,288-file archive and 849 complete Owner images still require separate physical readback. This block does not qualify other images or claim completion of the PyTorch rewrite. The fixed reference inputs are preserved whole; a fresh private-installation custody scan is outside this data-only scope.

To recheck, copy only incoming/ to a fresh directory, add tools/current_runtime/sub36_report_readback_r153_v1 to Python's import path, then call restore_reports.restore(directory, kind) for manifest, native and pure. Call join_reports.verify(directory, reference_path, cases_path, outer_path) using this publication's three complete inputs. It returns a new report without altering the published historical receipts.
