# HIA physical cursor: u8 increments

This candidate reduces one complete `to_view_sync_requires` body from 7,597 to 6,916 bytes through 33 reversible edits. It removes 16 pure arithmetic instructions while retaining the ordered memory/call instructions and the complete mutation and refusal suffix. Chained wrapping usize increments preserve every byte address; u8 OR preserves the zero test; the high-bit guard is expressed as an unsigned comparison.

## Actual validation

The complete original 205-function model passed all 289 original inputs, 58 first traps, 152 writing cases and ten original mutants under 60 CPU seconds, 90 wall seconds, 1 GiB and 12,000,000 instructions per case. Every full input/output, outcome, call count and ordered memory-event stream equals the original physical-cursor result. Actual model execution took 45.90440714099532 seconds; this is source-model evidence.

The actual 110-source package has 4,470 functions, 44,444 blocks and 210,372 instructions. One provider was compiled and linked with the 63 preserved original objects; all 64 stack checks and all 14 original limits passed. The actual image remains 16,777,216 bytes, SHA256 `2c635b544f7ff86483b6e11435abf0b0d7eac0021550ad10f013cff535e19211`, with zero image headroom.

The actual fixed native run passed all 11,812 original prefix frames, 384 repeated original reads and 24 boundary controls: 12,220 total frames, with all 140 complete raw Owner snapshots. The separate reader matched all five full streams and all 140 current/parent/original Owners. Actual fixed-run wall time was 27.632735532002698 seconds; the reader took 4.159712462998868 seconds. These observations do not establish a cross-run speedup or the complete original3043 gate.

The full machine-layout audit reconstructs all 128 old/new object text regions and 53,192 relocations against the two actual images. Target function machine bytes fall from 7,237 to 6,964, its frame from 3,648 to 3,392 bytes, and effective code end from 16,773,959 to 16,773,687. The final image still has 3,529 padding bytes and is 567 bytes beyond the preceding page boundary.

## Complete delivery and provenance

[COMPLETE_DELIVERY.json](COMPLETE_DELIVERY.json) binds all 117 complete payload paths, the complete source/model/native/fixed/paired originals, four full capsules and the complete model proof. [ROOT_REVIEW.json](ROOT_REVIEW.json) records independent whole Git readbacks, all 33 HIA inverse steps and the actual five-controller derivation review. Fourteen original non-main model definitions are byte-identical. Two original nested helpers are moved to module scope; event packing has identical AST, while unpacking additionally enforces the pinned decoded length before the existing complete EOF/hash checks. The first root predicate and its corrected scope are preserved in `root-controller-review/REVIEWER_PREDICATE_CORRECTION.json`.

The original native capsule was recovered byte-for-byte without recompiling. The first source capture's historical physical manifest was lost during executor reset; its recovered capsule is explicitly a new physical capture of all 113 exact original source files, with a separately retained source recheck. Historical physical identities are not reassigned.

Fresh65, full SOURCE, original3043 and new declaration qualification remain open for this candidate. Original limits and full-target counts are unchanged.
