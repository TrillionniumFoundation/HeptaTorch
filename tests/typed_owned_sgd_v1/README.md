# Typed owned SGD: independent actual momentum reference

This package is independent of the frozen plain functional SGD120 suite.
Its 168 fixed raw16 recipes cover Half/BFloat16, ranks 5 and 64, counts
0/1/31/32/33/65, and momentum 0, 0.1f, 0.5f, 0.9f and 1. The population
SHA-256 is `da11f4022cc7f5354a9f55ba1724962686ba94c519d6c31b0810641de4632dab`.

The actual official Torch2.15.0+cpu reference completed all 168 recipes:
840 defined-gradient steps, 504 None-gradient steps, and 168 actual
`zero_grad(set_to_none=False)` operations. Twenty recipes use empty tensors.
A None gradient remains distinct from an allocated, defined empty gradient.

The reference uses `torch.optim.SGD(..., foreach=False, fused=False,
differentiable=False)`. Each input gradient is installed by real identity
as_strided backward from an offset, noncontiguous seed. Raw16 parameter,
gradient, retained gradient, momentum buffer and alias images are saved at all
19 schedule events, including optimizer destruction.

The first buffer is observed as a raw clone with Version0. Subsequent steps
are checked against separately executed actual Torch `mul_` and `add_`
operations, retaining both intermediate images. This is not an arithmetic
model. The observed buffer Version increments twice. 188 multiplication stages
distinguish the original F32 momentum coefficient from an incorrectly
pre-rounded Half/BFloat16 coefficient. NaN payloads, infinities and signed
zero are compared as raw bits, without NaN canonicalization or tolerance.

## Reproduce the actual reference

```sh
"$TORCH_PYTHON" -I -B tests/typed_owned_sgd_v1/reference.py \
  --wheel "$OFFICIAL_TORCH_WHEEL" --output "$FRESH_REFERENCE"
```

The official wheel is pinned at SHA-256
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.
The maintained custody helper and its pinned official-member reader verify
the whole wheel and all 12,567 immutable installed members before and after
execution. The CPU capability is fixed to AVX2.

The initial execution receipt is in `records/reference168.json`. Complete raw
reference data, producers and environment receipt were archived as
`typed-owned-reference168.tar.gz` (2,219,641 bytes,
SHA-256 `280a78df4119bf0e54d2d89221631014dc3ccdc907c05b90baedcea4e989d184`).

**Native status: PASS for the complete168 population.** The complete gate passed
on the 2262-function true-view successor and was then rerun in full on the
combined 2269-function image, SHA-256
`57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126`.
That same combined image also passed the independent maximize96 package.
Each full168 run includes 840 defined updates, 504 None skips, 3,192 exact
whole-Owner refusals and 17,400 frames, with zero raw16 or metadata differences.
All 24,528 recorded Owners were completely read back: 2,816 unique Owners,
2,442 CAS blocks and 17,145,660,672 cumulative raw bytes.

The candidate owned implementation
uses optimizer kind3 on existing opcodes71–79. No native result is inferred from
a successful actual Torch reference. The first reference scope requires zero
dampening/weight decay and false Nesterov/maximize; broader optimizer options,
groups and complete PyTorch support are not claimed.

## Native comparison and full Owner readback

```sh
python3 -I -S -B tests/typed_owned_sgd_v1/run.py \
  --binary "$FRESH_NATIVE" --reference "$ACTUAL_REFERENCE" --output "$FRESH_NATIVE_RECORDS"
python3 -I -S -B tests/typed_owned_sgd_v1/owner_replay.py \
  --records "$FRESH_NATIVE_RECORDS" --output "$FRESH_READBACK_REPORT"
```

The native runner reuses only hash-pinned wire, physical Owner readers, CAS and
the plain-SGD transport methods. It compares every raw16 and metadata field
against the separately executed reference; it does not implement SGD arithmetic.
A case has 19 reference events, five defined updates, three None skips, one
zero-valued-gradient operation and 19 exact complete-Owner refusal checks.
Initial and final None steps, all public reads, and repeated buffer publication
must leave the whole Owner unchanged. All eight live-object tables are accounted
for at every event and final reclamation.

The momentum alias uses opcode159's **identity permutation**. This is restricted
to the exact identity-view geometry of these recipes; it must match the observed
identity-as_strided shape, strides, offset, raw bits, Version, real view flag and
base relationship. Opcode147's storage alias is not used as a substitute for a
true view. General arbitrary as_strided support is not claimed.

`--case ID` selects an explicit subset and cannot claim complete168.
`--keep-going` records additional independent numerical/metadata mismatches
without turning any mismatch into success. Structural/ownership failures stop
execution with their original frames and whole Owner witnesses preserved.

## Preserved failures and reader correction

The original 2260 candidate failed when opcode159 tried to retain a real
momentum view. Its original frames and CAS are preserved separately. The
successor permits the optimizer and view to retain the same real momentum
root, with both reference classes counted and independently released.

The first 2262 harness run then caught a reader-contract error: opcode147 query
word11 contains the exact public base Tensor token; opcode211/220 use a Boolean
base flag at that position. The harness now checks opcode147 against the exact
retained root token, while continuing to compare every actual Torch view/base
field and full physical Owner. No Torch expected image, numerical bit, Version,
schedule or refusal predicate was changed. The misread attempt is retained in
`records/native2262-protocol-reader-failure.json`.

The maintained replay was tested against three separate corrupted private
copies: changed decompressed block bytes inside valid gzip, an omitted block
manifest entry, and an omitted Owner observation. Every run exited1 at its
specific integrity predicate, produced no PASS receipt, and left every original
file unchanged. `owner_controls.py` reproduces these controls.

The successful subset24, failed candidate, complete2262 and complete2269 reports
remain named separately under `records/`; a subset or historical image is never
used to claim success for a later complete image.
