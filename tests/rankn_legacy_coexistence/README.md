# Legacy execution alongside live rank-N tensors

This finite suite checks the legacy runtime while a rank-5 F32 tensor, a rank-64
F16 tensor, and their two detached aliases remain live. It separately executes
the fixed 1,317-function parent, the 1,347-function candidate with only legacy
objects, and the same candidate with the extended objects present.

The actual three-session run passed **423 native frames / 1,494 assertions**.
All **18 shared numerical observations** match exactly across the three contexts.
The mixed session passed **80 direct legacy rank refusals** and **two late-frame
transaction refusals**, retaining the entire original Owner pointer, length and
bytes. Three further weak-Storage expiration refusals bring the full set of
recorded rollback observations to 85.

## Covered behavior

- F32 scalar broadcasting, multiply, sum, two backwards on a retained graph,
  gradient accumulation and clearing.
- Transpose views, ReLU, Saved-result backward, and exact leaf gradients.
- Legacy F64, F16 and BF16 multiplication, negation and preservation of source
  bytes, plus the legacy scalar numeric dispatcher.
- Releasing a public leaf while Saved references keep its Storage alive,
  successfully locking its weak Storage, then observing expiration after graph
  cleanup and release.
- Forty legacy command variants each presented with rank-5 and rank-64 inputs,
  including scalar dispatch, direct dtype/backward entry points and memory-format
  commands. Each returns the existing unsupported status 7 with whole-Owner
  rollback.
- A legacy mutation and allocation followed by a high-rank refusal in one frame;
  and rank-N construction followed by legacy clone via a request-local FE handle.
  Neither frame publishes its prefix mutation or allocation.
- Repeated full Owner audits, unchanged high-rank data and geometry/Storage/
  Version identities, independent geometry release, and ordinary graph
  collection reached through command finalization and public release.

This does not execute the full original 35-group gate, high-rank autograd,
arbitrary graph-reset modes, all legacy commands or the complete upstream API.
It gives no additional full-contract closure credit.

## Run

Both executables must sit beside their genuine `build.json` and complete
`runtime.hepta`. The suite binds both images and sources to successful complete
26-object native cold-build reports. The optional baseline must match the
published 1317 image `f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71`.

```sh
python3 -I -S -B tests/rankn_legacy_coexistence/qualify.py \
  --binary /absolute/path/to/rankn1347/native/heptatorch \
  --baseline /absolute/path/to/1317/native/heptatorch \
  --output /tmp/rankn-legacy-coexistence

python3 -I -S -B tests/rankn_legacy_coexistence/replay.py \
  --directory /tmp/rankn-legacy-coexistence
```

Without `--baseline`, the producer runs one mixed session. `--without-extended`
runs one legacy-only session. The independent replay requires the complete
three-context comparison.

## Retained actual records

[`evidence/report.json`](evidence/report.json) records the actual source, image,
build and per-session counts. `evidence/actual-records.tar.xz` contains every raw
request/reply frame, complete retained Owner bytes, all individual observations,
the actual build receipts, and the exact producer/reader/original transport
sources. The original transport is SHA-pinned and used without modification.
Native binaries and complete aggregate HIA sources remain external pinned build
inputs rather than repeated in this archive.

```sh
python3 -I -S -B tests/rankn_legacy_coexistence/restore.py \
  --output /tmp/rankn-legacy-originals
python3 -I -S -B tests/rankn_legacy_coexistence/replay.py \
  --directory /tmp/rankn-legacy-originals/actual
```

The independent reader parses all wire records itself, checks literal expected
numeric and gradient bytes, and rechecks all 85 complete Owner observations
(59,417,040 logical bytes across observations). It does not import the producer's
parser or launch native code. Successful native termination and EOF remain
the original source-bound process observations.
