# Actual triangular allocation failures and recovery

This separate resource gate executes both `tril` and `triu` for all six supported
dtypes under an actual 20 MiB child address-space limit. Both source tensors have
rank 64 and one physical storage element with zero strides. A 4096-by-4096 output
requires 16, 32, 64 or 128 MiB according to dtype; a 64-by-64 recovery output fits.
The complete `/proc/<child>/limits` observation is retained and independently read.

Each of the twelve sessions checks a direct allocation refusal, a successful
small-output prefix followed by allocation refusal, and a mutating prefix
followed by allocation refusal. Every failed frame must preserve the entire
committed Owner and pointer and publish no partial responses. The same child then
executes a successful small request. Its complete numerical payload, metadata,
Storage, Version and rank64 geometry are checked, followed by complete release
and a stale-handle refusal. Noncanonical Bool input bytes must normalize on output.

The exact triangular2275 image passed **36 real allocation failures, 12 same-child
recoveries, 12 successful-prefix rollbacks, 12 mutating-prefix rollbacks and 12
stale-handle refusals**. Its 96 frames, 132 complete Owner observations and 48
rollback frames passed the pure reader. All 255 original files and 92,271,168
logical Owner bytes were read, without executing HIA or Torch during replay.
See [the native report](native2275.json) and [pure replay](replay2275.json).

The independently built combined2305 image also passed this entire unchanged
population and full replay: [native2305](native2305.json),
[replay2305](replay2305.json). Each report binds its own complete source and ELF.
The strengthened reader recomputes every summary count from the actual replayed
outcomes and checks the frozen totals. A [negative control](counts-control2305.json)
changes only the claimed failure count from 36 to 35 in a separate complete copy;
the reader rejects it after replay. All 254 other original files are unchanged,
and the original successful evidence is preserved.

The first native execution passed. Its initial reader loaded two separate Python
`Payload` class identities and failed before reading the first resource request.
The [complete inverse of the import correction](reader-identity-fix.json) retains
that error and changes only module sharing. The same entire resource population
was then natively rerun and completely replayed. HIA code, cases, numerical and
Owner predicates were unchanged. Original successful execution and failed-reader
evidence are preserved separately from the corrected result.

```sh
python3 -I -S -B tests/rankn_triangle_resources_v1/verify.py \
  --mode native --runtime /absolute/native/heptatorch \
  --build-report /absolute/native/build.json --output /new/resources
python3 -I -S -B tests/rankn_triangle_resources_v1/verify.py \
  --mode replay --runtime /absolute/native/heptatorch \
  --build-report /absolute/native/build.json --native /new/resources \
  --output /new/resource-replay
```

This gate uses independent ownership decoding and analytic all-retained extreme
diagonals to verify recovery. General triangular numerical correctness uses the
separate unchanged 4,944-case actual-Torch population. Resource errors are
specific to the observed child limit; this does not assert arbitrary OS resource
behavior or qualify every accelerator/allocation path. Each successor executable
must run this gate independently.
