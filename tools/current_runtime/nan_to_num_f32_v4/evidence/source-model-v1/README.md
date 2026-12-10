# NanToNum source and model evidence

This snapshot contains source-model evidence and no native machine-code execution or raw native Owner streams. The final aggregate SHA256 is 7679d46f8e0cd6816ac9d13db76b6fa7e7f7a8f5e3f5ffe47e5fc9e1da02a7dc.

Completed source checks comprise 384 arithmetic cases / 20,160 word comparisons, 7,505 layout inputs / 22,515 layout comparisons, the complete original800 source inverse with 716 physically bound files, 62 source corruptions / 124 production refusals, six actual existing-contract refusal controls, and original parser/partitioner admission of 1080 functions into 22 source units. The 345 prior-failure inputs are a subset of the extended matrix and are not counted twice.

## Full archive

[source-model-evidence.tar.xz](source-model-evidence.tar.xz) contains 217 complete regular members including its internal manifest, with 70,136,111 uncompressed bytes. Archive SHA256: adba29bd7408f5915ba4b5772452e3bddc700ae07f48a9c83bdc2c97a6a7e6a2. Git blob: a662278f1df524a9d6e5ffff8e98da35f6b23850.

[archive-manifest.json](archive-manifest.json) lists every input member, byte size, mode and SHA256. Identical bytes appear as MANIFEST.json inside the archive. Every member was independently read back from the finished archive and compared with its entire source bytes and mode before publication.

The archive preserves all four source revisions, complete original and expanded fixed-reference reports, every retained original/intermediate/final model checker, full numerical failures, complete source proofs and aggregates, all parser partition units, child-process receipts and both output streams, collected authoritative terminal job statuses with full outer output, and the available exact execution commands. The original 384 arithmetic / 585 layout matrix and the additional 6,920 layout matrix remain unchanged throughout the source fixes.

Historical failures remain failures: initial 1,990 layout mismatches, intermediate 417 mismatches over 345 inputs, Python-version preparation failure, and revision-3 FileExistsError in the sealer. The 45 actual intermediate isfinite observations and pinned upstream source files are included.

## Reproduction boundary

Archive paths reproduce the recorded workspace relative to /home/qq/heptatorch-work/20261210-96be4b2d. Model scripts contain absolute execution bindings. Reproduction must use those bindings or an explicitly derived and validated new binding while preserving reference hashes, HIA source, interpreter body and comparison functions.

The first retained model checker was reconstructed after the local executor became unavailable. It uses the recovered exact prior interpreter and unchanged remote reference/HIA bytes. Its report explicitly does not claim byte identity with the lost initial checker; that lost checker is not presented as recovered evidence.

These preliminary probes do not replace the complete provenance checks required by the separate native qualifier. Final native qualification still requires fresh combined-source compiler/linker outputs, strict reference provenance, actual execution, terminal processes and complete physical rereading. Full PyTorch completion remains false.
