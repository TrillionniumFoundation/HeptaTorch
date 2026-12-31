# Compact ordered-zero HIA composition

The HIA body preserves all sixteen ordered byte loads, every first trap and the
complete mutation/refusal suffix. It removes 28 pure conversion/address operations
by sharing the usize base and folding each word in u8 before its final u64 cast.
The complete body is 6,510 bytes and 117 ordinary instructions, compared with
8,064 bytes and 145 instructions in the prior ordered-zero body.

## Actual source, build and model results

Complete preparation passed with 4,470 original signatures/effects, 44,442 blocks,
210,380 instructions and 64 units. The current source was derived from the full
actual run52956927656 source, with one provider-body inverse. All other original
prepared source files and all 14 limits remain bound and checked.

The first compact native attempt compiled its provider successfully but its
subprocess audit still expected two compilers. The full failed attempt is retained.
The corrected audit admits exactly one compiler followed by one linker. The
subsequent build passed, reusing 63 fully checked original objects and freshly
compiling one provider. Every one of the 64 complete objects and stack paths was
checked. The resulting image is 16,773,120 bytes, SHA256
`f8098b82879f2259edb98a256c5ba598a12a5d63d93fa8ca2e66b697290babcd`,
leaving 4,096 bytes under the original 16 MiB limit.

The actual complete model passed 279 cases, 58 first-trap cases, 152 writing
cases and nine rejected mutated implementations. Its entire original 205-function
closure is preserved. All 279 current inputs, outputs, outcomes, call counts and
decoded ordered memory-event bytes were compared with the frozen prior279 proof.
The original 137 canonical cases and 142 bit/partial-word cases remain intact.
At 2,048 nodes, modeled instructions decrease from 439,423 to 410,695. Model elapsed
43.920899658 seconds and child CPU43.64649 seconds remain inside the original
60 CPU/90 wall/1GiB limits. This is an instruction-count observation, with no claim
of a controlled wall-time speedup.

## Actual native replay and complete raw capture

The fixed original replay passed in23.774343182 seconds. It includes11,812 original
frames,384 repeated query frames and24 boundary frames, for12,220 total frames.
All140 observed Owner raw snapshots are retained. The independent complete reader
passed in5.471857070 seconds, comparing all five complete streams, every actual new
Owner against both the older actual Owner and the original expected Owner, all150
older files and all24 boundary contracts. It added no native execution.

Six lossless capsules retain the source, failed native attempt, successful native
attempt, model, fixed native trace and independent readback. Each contains its
complete member census, whole payload hashes, ordered parts, gzip/tar EOF checks
and actual full byte roundtrip report. The delivery ledger lists all130 Git-frozen
components and records the earlier failure separately from later success.

This checkpoint remains a diagnostic composition. A fresh65 build under formal
admission, both full original3043 runs and full SOURCE are separate open gates.
The currently running formal zero workflow and the existing qualified ScalarType
profiles retain their original inputs and accounting.
