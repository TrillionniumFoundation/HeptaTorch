# Actual Torch argmin/argmax gate

The complete gate passed on the 2,441-function native HIA image. The actual
reference is Torch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 selected before import
and one thread. Three loaded official package members and every reference
source are checked before and after collection.

| Check | Actual count |
| --- | ---: |
| Fixed recipes | 766 |
| Actual Torch / native population calls | 7,242 / 7,242 |
| Successful results | 6,906 |
| Actual dtype/axis/empty-domain refusals | 336 |
| I64 indices compared exactly | 17,568 |
| Retained true-view cases | 15 |
| Existing requires_grad F32 leaves | 3 |
| Additional protocol/late-transaction refusals | 21 |
| Stale-input rollback controls | 767 |
| Real allocation refusals / smaller recovery calls | 2 / 8 |
| Request-local reference success control | 1 |
| Native frames / complete Owner observations | 11,172 / 12,997 |
| Native sessions with clean EOF and exit | 50 |

The fixed input-only fixtures cover ranks 0–64 for F32, I64, F64, F16 and
BF16; flattened and dimension modes; signed axes and keepdim; scalar axes
0/-1; signed zero, subnormals, infinities and NaN signs/payloads; repeated
extrema and NaNs across vector boundaries; all floating exponent classes in
long vectors; permuted, gapped, overlapping and broadcast geometry; empty
outputs and empty reduction extents; Bool refusals and invalid dimensions.
Python calculates no expected argmin/argmax output.

```sh
/path/to/pinned-torch-python -I -B tests/rankn_arg_reduce_v1/reference.py \
  --output build/arg-reduce-reference

python3 -B tests/rankn_arg_reduce_v1/run.py \
  --binary build/arg-reduce2441/native/heptatorch \
  --build-report build/arg-reduce2441/native/build.json \
  --reference build/arg-reduce-reference \
  --output build/arg-reduce-native
```

For a cumulative image, pass its complete `--expected-source-sha256`.
The binder verifies every fresh object, actual compiler/linker streams, full
link request and executable, exact added kernel bodies and inherited helper
dependencies. It accepts the unchanged dispatcher body under a later alias.
The numerical predicates and actual reference remain identical.

All eleven result snapshot fields, including complete physical/logical I64
bytes, match actual Torch. Complete Owner observations check independent
Storage/Version ownership, source and previous-result immutability, results
surviving input/view release, and full reclamation. Retained views keep their
actual roots alive after public-root release.

For requires_grad leaves, the gate observes the full ordinary factory tensor
before opcode 202. Enabling requires_grad must change only descriptor word 4.
The narrow leaf decoder checks that complete observed source state throughout
reduction and reuses the unchanged Owner census. Results have no graph,
gradient, view or retained-input ownership.

The allocation probe uses an admitted `[4096,4096,1]` broadcast input. Reducing
axis 2 requests a 128 MiB I64 result under an observed 56 MiB address-space limit.
Both operations fail with status 3, preserve the complete Owner, and are
followed by eight small successful calls in the same process. This is
smaller-request recovery; identical-request recovery is not claimed.

The first native compilation failed because the new hand-written functions
reused SSA names across blocks. Mechanical block alpha-renaming repaired that
syntax issue; the fresh build passed all 44 units. The first gate then passed
all 766 numerical recipes but failed its OOM setup: `[16777216,1]` exceeds the
inherited per-dimension constructor bound. The equivalent admitted geometry
above fixed the setup, and the complete gate was rerun fresh. Both failures,
the original successful population receipt, and the unchanged numerical oracle
remain recorded in `qualification.json` and the development artifacts.

Raw frames, full Owner CAS, actual references and build streams remain in the
development run directories. The compact qualification records their exact
identities. No independent pure replay, full installation archive, global
default promotion or full PyTorch rewrite completion is claimed.
