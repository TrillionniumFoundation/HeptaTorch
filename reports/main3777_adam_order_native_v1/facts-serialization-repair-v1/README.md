# Adam16 source admission: complete failed-run evidence and exact facts serialization repair

## Actual failure

Run 50473945585, attempt 1, job 155741029198, head 10b73612a625dcbefe901816b0fae256f90d702d completed with failure. Source admission failed at source.py line 387. Native compiler, linker, and Adam16 application stages were skipped. The five supervised source subprocesses themselves completed successfully; the consumer's compound source-admission predicate then rejected the final report.

The complete original log was received and decoded using the unchanged strict 12-field transport, base64/zlib, UTF-8, JSON, EOF, Adler32, and whole SHA gates. It contains 36 complete original reports, 5,921,093 bytes, transported by 91 chunks in 40 streams. Every original report is retained in actual-reports/. The original official failure and all original reports remain unchanged.

The uploaded artifact is 17306059793, 27,243,034 bytes, SHA256 3e3add56c9f34cfff7e4197c438317babc7563685cf992f07a4bcabaeae8f7b6. Its ZIP bytes were not received in this review.

## Confirmed producer/consumer disagreement

The original frozen facts file is 3,744,977 bytes, SHA256 8149341040db912dfc111f417afc4257e206e6de0ab2df23375f4e66f5d5958a. The producer first checks the complete rebuilt object equals those frozen facts, then hashes the rebuilt object using its original builder's sorted, indented JSON serializer. That output is also 3,744,977 bytes, SHA256 7c509c3024a6835de000c85e50f9a081cc4b70b349a7fe8dda2154e1b637bea5. It exactly matches the actual complete_rebuilt_facts report.

The complete actual facts were parsed and compared. All values and array ordering are preserved; 3,810 objects differ only in object-key insertion order. The consumer incorrectly required the sorted serialization's SHA to equal the frozen insertion-order file SHA. Eleven preceding operands of that exact compound predicate pass; this one operand fails.

## Four production files

The current bind() function receives two explicit edits. It reads the full pinned frozen facts, reconstructs the producer's unchanged JSON serialization, retains the complete frozen-file-to-plan identity check, and compares complete_rebuilt_facts to the reconstructed serialized identity. The ancestor bind, source producer, HIA, Owner, cases, numerical and refusal expectations, budgets, and all later source/ABI checks are unchanged.

The native contract updates only source.py's identity. The application contract updates only the native contract and source identities. The workflow updates the matching three source pins and the two contract identity literals, with every original workflow step retained. The complete old/new four files, exact edit records, and forward/inverse derivations are in the patch capsule.

The first patch-constructor attempt rejected an ambiguous needle because it occurred in both ancestor and current bindings. That guard failure is retained; the successful recipe uses the unique current-binding context. This was a construction failure before a mutation, not another CI run.

## Completed review and replay

The receiver completed 344 checks over the actual original transport. The exact failure diagnostic completed 3,950 full-data/source checks. The complete fresh replay independently fetched 19 fixed dependencies, repeated reception and the full diagnostic, checked 19 official-run/process predicates, and reproduced the entire 499,803-byte diagnostic byte for byte. Its complete replay result is 601,825 bytes, SHA256 11033c795561584ded8ce90e680dde7fa31dab1bfdce622091b885f324dd06ea.

Reproduction: read replay.js and replay-inputs.json, then call new Function("return (" + replaySource + ");")()(packet, readBlobRawString). The callback must return the complete UTF-8 Git blob contents for the supplied immutable SHA. All dependencies are fully pinned in the packet. No Python, HIA VM, native compiler, linker, Torch, or archive execution is performed by this hosted replay.

## Qualification boundary

This is complete receipt of the original source-stage failure plus an exact source-contract repair. The original failure is not reclassified. The repaired Python/source workflow and all native/application stages still require a fresh real run. On-disk aggregate/module rereads, actual ELF/image production, and raw ZIP bytes have not been received or executed here. Qualification remains HOLD_PENDING_ACTUAL_REPAIRED_RUN.
