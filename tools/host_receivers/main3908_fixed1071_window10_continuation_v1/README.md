# W10 bounded continuation — SOURCE only

This is a separate continuation for original receiver run 50555634386, window 10, job 155998393416. The original execution cell `g9:260` remains **UNKNOWN**. Its START and guard are not rewritten, and this package does not claim that the original executor reached a terminal.

The fixed read-only recovery `d4dc0abc525593044d17be7ef0b3f450b2e378b6` recovered all 27 part indexes and bytes for 992–1018. It independently made 30 stream calls: two metadata streams, those 27 parts, and the unavailable raw object for 1019. The final probe row remained `READ_DISPATCHED`; the complete exception’s IO record contains the explicit 404. Both records are retained. This history must not be described as never having been decoded again.

## Exact continuation

The original Window source is derived by four explicit reversible edits: its factory name and Saved parameter, its two metadata-source calls, and its per-part source call. Every original official-job, complete source, metadata, prepared-log hash, EOF, 12-field chunk, full stream order, part population and per-window resource predicate remains. Its complete whole-file finalizer is byte-for-byte unchanged.

The saved verifier keeps all original 12-field and encoded-stream checks but consumes already saved raw bytes instead of inflating them. Its own proof explicitly says that it did not issue a new deflate/Adler verification. For old parts the original complete transport proof is retained without rewriting; a separate current audit binds every encoded stream, immutable saved index and complete raw SHA.

The new attempt may call the original decoder only for 1019–1022, in order. Metadata and prior 992–1018 are reread and verified without inflation. It reuses the 27 original indexes and creates four new indexes with the **new** START and explicit independent provenance. It then invokes the unchanged finalizer for file 840 using saved part 992. File 841 remains incomplete; 30 full index pins, 993–1022, are returned as the W11 carry.

The original limits stay: 675,000 raw bytes per part, 900,000 canonical base64 characters, 16,384 characters per chunk, 1 MiB per stream, 4 MiB encoded per window including metadata, 64 MiB raw/referenced bytes and 256 files including metadata. The unchanged original Window recomputes those limits over all 31 streams and both metadata records. This package does not allocate the complete 20,604,565 raw window bytes or the complete 25,578,109-byte file 841.

## Source preparation and later Root invocation

The exact entry is `7cf54b452fc26f5bb51143cd78fb3809eb389ec2`; its pending input is `5d750f043a5f121936d69b8a36b1e2fd86e2d40c`. `profile.json` fixes all original sources, the unchanged reviewed IO `4e7c306761895df10954a0fd722e0bfe0b4bb1b6`, the new programs and the complete recovery evidence.

`loadMain3908Window10BoundedContinuation(input, {readBlobRaw}, {execute_actual_continuation:false})` returns HOLD after complete source validation. It performs no actual log/part reads, claim, START creation, Git mutation or stream decode.

After Root has reviewed and published this SOURCE package, it can call `prepareMain3908Window10BoundedContinuation` and then `deriveMain3908Window10ContinuationAuthorization(prepared, input, actualSourcePublicationCommit)`. The latter is a pure document generator. Root must persist and fully read back the resulting GO and then the new START before invoking the actual entry. Those documents are **not** generated or published in this SOURCE deliverable; current GO, START and terminal remain null.

The exact later option is `execute_actual_continuation:true`. The caller supplies only immutable Git blob read/create tools and synchronous state get/set. The new entry independently rereads and compares every GO and START field before payload access. Its guard belongs only to `main3908-fixed1071:window10-bounded-continuation-v1`. The inherited guard is runtime-local; a runtime reset is not authorization to invoke it again.

`execution-interface.json` specifies the complete interfaces, authorization string, sequencing, result schemas and failure obligations. No original job-log API, ZIP/TAR reader, native executable, Torch or ref operation is present.

## Persistence and byte-only CollectionJoin

All new metadata is captured as complete text before publication. The IO issues an exact expected-Git-SHA GET before CREATE. An unknown CREATE is preserved and, if state capture remains available, receives one read-only probe; execution then stops even if that probe finds the expected object. It never repeats the mutation. State/capture failures keep the full local value and both primary and secondary errors.

The new terminal uses the existing byte-only terminal schema accepted by the unchanged CollectionJoin `b82ced78b5193990e2da7adbb62155def6b3adfe`. Its `complete_start`, payload IO and return identify this new continuation. Its `complete_independent_continuation` additionally binds the old START, the complete recovery receipt, the 30 historical recovery calls and the old UNKNOWN status. This is a new completion of saved bytes, not a reconstructed old terminal. The original native, numerical and application qualifications remain false.

After any actual stop, do not call the runner again. Root may persist already captured exact text or perform read-only expected-SHA resolution. Any further decoding requires a separate, explicit reviewed continuation.

## SOURCE evidence

The full source preflight has 342 recovery/context checks. The independent finite control program has 23 explicitly NON_NATIVE cases and 146 assertions: saved 27 versus allowed four, complete offset/hash/field checks, unchanged old indexes, wrong START/GO, repeated claim, capture failure and null/undefined unknown CREATE. It uses tiny fake IO and fake new decoder returns; it does not invoke the actual Window or any actual compressed stream.

The complete SOURCE reviewer adds 120 checks. A fresh replay fetched 39 complete immutable source/evidence blobs and reproduced the complete 332,977-byte result exactly. The initial source-plan shape error is preserved with its full error and narrow forward/reverse correction; fixed source-plan fields contain full objects rather than ordinal scalars.

No actual W10 continuation has run.
