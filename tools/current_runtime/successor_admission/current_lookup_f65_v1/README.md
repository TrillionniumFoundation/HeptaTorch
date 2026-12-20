# Current f65 NONSCAN lookup component

This is an independently executable, conditional source proof for f65
(3,752 functions). It handles the current wrapper's two old-alias calls,
the complete unsigned rank split, and the actual error-word byte frame.
It does not replace an original source33 callback.

## Recover and replay

From the repository root, use a new output directory:

```sh
python3 -I -S -B \
  tools/current_runtime/successor_admission/current_lookup_f65_v1/verify.py \
  --output /tmp/heptatorch-current-lookup-independent
```

The reader verifies all 143 transport parts and the complete compressed/raw
archive, restores all 106 originals (39,092,861 bytes) with exact modes, then
re-runs the unchanged main proof and error-prefix supplement. Entire proof
and control output bytes must match the original outputs. The reader uses
only Python's standard library and runs no native executable or Torch.

The first independent recovery completed with exit 0, complete stdout/stderr
and no stderr. It reproduced the 227,374-byte main proof, 43,027-byte controls
and 4,407-byte prefix proof exactly. The original streams and the fresh
replay streams/input ledgers are included.

## Proven scope

| Component | Actual complete check |
|---|---|
| Original gates | Both old API identity and old single-alias checker still reject f65 |
| Projection | Exact whole-body header projection of the current previous wrapper, checked forward and backward |
| Selector | 16 full-u64 node/kind cells at admitted capacity 65,536 |
| NONSCAN wrapper | Zero path has no extra access; rank [0,4] returns the stable repeated result; rank [5,2^64-1] refuses with error 7 |
| Repeated alias | All 15 complete read-only dependencies; direct/indirect error tails cannot produce a nonzero result |
| Error frame | Actual getw/putw loops cover exactly bytes [0,8); error 1/7 preserve an existing nonzero error |
| Clean prefix | All initial errors [1,2^64-1] return zero after the single error-word read |
| Negative controls | 26 main controls plus one independent prefix control rejected |

This byte-frame check uses the current **64-bit target semantics**, including
64-bit usize. It is not a cross-architecture theorem. All claims concern
normal returns with valid reads; a failed memory access does not imply rollback.

## Remaining premises

Original-recipe descriptors, including same-frame temporaries, still need a
complete proof that their kinds exclude 63320 and 63321. Original owner,
layout, capacity, valid-read, phase and provenance obligations also remain.
Successful repetition assumes no concurrent external mutation.

The original preflight marks a normally returning stage as PASS. Its callback
must not be replaced by this component's conditional result. Full integration
must discharge all remaining premises or reject explicitly. The old API,
preflight callbacks, default runtime and HIA source are unchanged by this
publication. Source33, original35, global ownership and the full rewrite remain
unqualified.

PROOF.md explains the complete argument. STATUS.json records the scope.
archive-manifest.json binds every original path, byte count, hash and mode;
stored physical identities are provenance, not identities of restored files.
evidence/ contains complete first-run outputs, and independent-review/
contains complete fresh replay records. Its restored source copies map by
whole content to the same 106 archived members and are not mistaken for the
first execution's physical files.
