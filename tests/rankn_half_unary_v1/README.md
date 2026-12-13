# Exact native F16/BF16 unary qualification

This suite qualifies opcodes 181 and 182 in the fixed complete1660 native ELF.
Its scope is CPU, same-dtype F16/BF16, rank 0–64, no autograd, and the three
actions neg, abs and sign. The HIA source and complete cold build are bound by
`check_build.py`; no parent image's numerical acceptance is inherited.

## Executed populations

| Gate | Recipes or controls | Calls | Frames | Complete Owner observations | Native children |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full actual Torch/native matrix | 1,136 | 3,408 | 8,023 | 7,952 | 71 |
| Refusal, retained-view and resource controls | 76 refusals; 30 view calls; 6 OOM/recoveries | Separate controls | 210 | 238 | 4 |
| Total retained physical evidence | All above | Matrix and controls have separate call counts | 8,233 | 8,190 | 75 |

The matrix compares 958,440 half-width results. Each dtype covers all 65,536
encodings in contiguous vector chunks and again in a stride-two scalar path.
Additional inputs cover the frozen 570 geometry recipes, ranks 0–64,
transposes, offset storage, overlap, zero strides, channels-last layouts,
vector-prefix/tail boundaries and high-rank axis coalescing. Six huge-empty
and sixteen extreme empty-width recipes are included in the matrix.

The eleven literal fields compared with actual Torch are dtype, shape,
strides, offset, numel, width, storage_bytes, physical_hex, logical_hex,
version and is_view. Inputs and all earlier results remain unchanged; result
Storage/Version objects are distinct, survive input release and are reclaimed.

The independent integer oracle uses exponent/sign arithmetic, Cartesian
addresses and CPU vector-tail geometry to calculate result bits. It uses the
actual observed output strides to select geometry. Thus output layouts are
checked against literal Torch observations, not claimed as an independent
layout prediction. The replay reads complete retained wire and Owner bytes
through a separate wire decoder but shares the native controller's semantic
checker. It is **not** a second independent numerical oracle.

## Reference custody and exact CPU scope

The reference is Torch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2, one intra-op and
one inter-op thread. The official wheel SHA-256 is
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.

The collector holds the existing exclusive private-prefix lock across both
complete installation checks and the entire collection. It verifies all
12,567 wheel members (751,277,549 bytes) and 8,399 copied Python/support
files before and after; both identities are identical. It also verifies the
whole wheel, loaded Torch members, producers and actual output population.
The reference report, environment binding and process receipt are committed
in `reports/`. The original observation stream has SHA-256
`e46b2ef9c132c9339a325a6daa04afe8d15b4aed5ffe9dea3565b79ca5495253`.

For neg/abs, the fixed reference preserves NaN payloads in vector prefixes,
quiets F16 scalar NaNs and canonicalizes BF16 scalar NaNs. The implementation
computes the coalesced inner span and 32-element vector-prefix boundary in
HIA. These payload choices are explicitly scoped to the pinned CPU reference.

## Controls and complete evidence

Malformed versions/actions/reserved words, wrong dtypes, stale handles and
late mixed-transaction failures retain whole-Owner rollback checks.
Genuine views are exercised at ranks 0, 1, 4, 8 and 64 after public-root
release. New output Storage and Version objects remain independent and
survive view release.

Each of three actions for each dtype encounters a real allocation failure
under an actual 24 MiB RLIMIT_AS when requesting a 32 MiB result, followed by
an 8,192-byte successful result in the same child. The six resource failures
are separate from the 76 protocol/transaction refusal count. All child
termination, empty stderr, exact stdout, EOF and full physical evidence
counts are checked.

The committed files are source and compact reports/process receipts.
The original full wire streams, Owner CAS blocks, per-case records, reference
observations and cold-build outputs are retained at the paths recorded in
the reports. They are required to replay the original execution and are not
represented as embedded in these compact reports. A fresh checkout can
produce a fresh complete evidence tree with the commands below.

## Cold builds and retained failure

Two standard cold builds, cold2 and cold3, independently compile 31 objects.
The unchanged complete cold-pair reader verifies 100 byte-identical files
and 32 separate compiler/linker process records. Both produce the exact
6,647,808-byte ELF with SHA-256
`a8c0a92dd6e472e925248fbfb247ede389af9886fc74dccd586bb27cc2403a3b`.

An earlier outer job compiled cold2 successfully, then failed while pairing
it with the initial cold1 because cold1 used an external source directory.
The unchanged reader required the original source directory beside each
native directory and correctly rejected that layout. Its exit 1, traceback
and process receipt are retained in `reports/initial-pair-failure/`.
Cold3 was compiled independently in the standard layout and the original
reader then accepted cold2/cold3. No receipt was relabeled or copied to stand
in for a second compilation.

The default build entry point, without `--parent`, also reconstructed the
entire ancestry and passed the portable source checks. That check-only run
does not count as a native build or numerical qualification.

## Reproduction

Build two new cold directories with
`tools/current_runtime/rankn_half_unary_v1/build.py` and the exact compiler
and linker documented by its profile. Preserve each complete source/native
directory. Use the fixed verified private Torch prefix and its original
single lock for the reference; do not substitute a different installation.

```sh
/absolute/private-prefix/bin/python3.12 -I -B tests/rankn_half_unary_v1/reference.py \
  --wheel /absolute/private-prefix/pytorch-reference-wheel.whl \
  --lock /absolute/private-prefix/strict-oracle.lock \
  --copied-manifest /absolute/private-prefix-copy-manifest.json \
  --output /absolute/new/reference

python3 -I -S -B tests/rankn_half_unary_v1/native.py \
  --binary /absolute/new/cold2/native/heptatorch \
  --build-report /absolute/new/cold2/native/build.json \
  --reference /absolute/new/reference --output /absolute/new/matrix

python3 -I -S -B tests/rankn_half_unary_v1/replay.py \
  --execution /absolute/new/matrix --reference /absolute/new/reference \
  --build-report /absolute/new/cold2/native/build.json \
  --output /absolute/new/matrix-replay.json

python3 -I -S -B tests/rankn_half_unary_v1/controls.py \
  --binary /absolute/new/cold2/native/heptatorch \
  --build-report /absolute/new/cold2/native/build.json \
  --output /absolute/new/controls

python3 -I -S -B tests/rankn_half_unary_v1/controls.py \
  --replay /absolute/new/controls \
  --build-report /absolute/new/cold2/native/build.json \
  --output /absolute/new/controls-replay.json
```

Omit `--limit` for full matrix qualification. All output paths must be new.
The unchanged full cold-pair reader is exposed as
`check_build.check_cold_pair(first_report, second_report)`.

## Remaining scope

The native aggregate contains 1,660 HIA functions, which is an implementation
count, not the number of completed public PyTorch contracts. This increment
does not close promotion, autograd, accelerators, out/in-place variants or
all inherited operator regressions on this new image. Canonical800, default
integrated1409 and the 23-profile registry remain unchanged. Full PyTorch
closure remains HOLD.
