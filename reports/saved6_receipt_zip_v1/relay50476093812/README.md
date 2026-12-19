# Saved6: actual complete receipt bytes for windows 0 and 1

The unchanged fixed01 receiver executed against the actual relay run 50476093812 at commit 154484f1e51101768edfdd58130bad5062f9cb2b. It received all 42 Git payloads, reconstructed both complete ZIP byte streams, and decoded and checked all 4,144 archive members (107,722,221 expanded bytes).

The publication retains the complete transport index; every payload, including all 26 base64 parts containing the original ZIP bytes; the complete actual run, jobs, artifacts and job log; the exact executing workflow and source lock; the actual host input packet; and the complete host result. The 18,481,396-byte host result is split into eight UTF-8 files under `complete-host-result/`. Concatenate the parts in manifest order without inserted separators. The combined SHA-256 must equal `62d01d494f2951a6b3756fad90618e53b7d1ff8223ea680d8cb09cc40c1d2ced`.

## Verified scope

- Window 0: 2,072 members and 59,922,663 expanded bytes; 2,051 known original member identities matched.
- Window 1: 2,072 members and 47,799,558 expanded bytes; 2,051 known original member identities matched.
- Every complete raw ZIP, central and local record, member content identity, CRC, descriptor, source-known identity and original inventory binding was checked by the published receiver.
- The independently replayed official reader passed all 36 selected-window custody checks. Its 50-check source review, complete source capsule and complete actual result are included.
- The payload text and index total 33,237,639 bytes, within the unchanged 33,554,432-byte limit.

## Remaining application gate

This result establishes complete receipt bytes and original inventory and selected-job custody for windows 0 and 1. The original parent run 50466134902 remains failed, with window 2 still outstanding. The primary Saved6 native22, reference, process-custody and application qualification summaries fall in window 2. Application mathematics has not been recomputed here. No archived program, Python, HIA native image or Torch program was executed by this host receiver, and no full-acceptance coverage counter was changed.
