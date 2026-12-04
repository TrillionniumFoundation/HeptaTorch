# Exact spatial reconstruction and combined 813 replay

This evidence binds the combined 813-function image to source
`ae87d68f5696a718032bdbca28e040bd27fea155f2d14db68ccdbb1bfdd50eb5`
and ELF
`cad0cd294455740534a137ce8759eb3f073f3ec6d6c6a30ff149ba2d16dd0e53`.
Its pointwise parent is the corrected 790-function source
`6a32b698510d3af04859dc30f796eeea9953151fa3806f8da8b1dad1ed9e9953`.
The exact PR117 spatial source and its AD-capable square are retained, together
with the explicit integral product axis command 130.

## Reconstructing the spatial prerequisites

`tools/current_runtime/unified_cpu/rebuild_spatial_inputs.py` accepts the frozen
775-function aggregate as `--base-source` and creates a new `--output`
directory. It invokes the ten original projectors in dependency order, checks
every projector digest and resulting aggregate digest, and records the complete
sibling Python/HIA input surface. Supplying both `--compiler` and `--linker`
also creates the three exact executables needed by the spatial qualification:

| Aggregate | Functions | Reproduced ELF SHA-256 |
| --- | ---: | --- |
| Bias-first parent | 785 | `41d17a95bdc89b37bd9050c63372a244497c32114b7ef9c2366f5340fc3e380c` |
| Slow-route parent | 787 | `6d4f452a6fb1d5db9bab6840ff23aa8a6e5ba624d44abf0cfb63b71e658d72e7` |
| PR117 spatial/FMA | 797 | `e2da21ee898d490b3083d7fe4925fa39a4cda26e26b2bd3a1ed7f199892c5d03` |

The three native builds compare all 45 original object records. The source,
manifest where recorded, compiler, linker, and executable pins match their
original receipts. `reconstructed-v1/` retains those fresh build receipts and
the reconstruction report. `reconstructed-source-only/` records a separate
source-only invocation. The three refusal controls cover a wrong base source,
an unpaired tool argument, and an existing output directory. Construction does
not execute a runtime or qualify PyTorch behavior.

```bash
python3 -I -B tools/current_runtime/unified_cpu/rebuild_spatial_inputs.py \
  --base-source "$FROZEN775_SOURCE" \
  --output "$NEW_SPATIAL_INPUTS" \
  --compiler "$HIA_COMPILER" \
  --linker "$HIA_LINKER"
```

## Preserved default-reference failure

The unmodified PR117 verifier, with only the candidate source/ELF identities
rebound, stops at its complete historical FMA-report comparison.
`strict-117-v3.stderr` preserves that failure. The current installation receipt
has SHA-256
`7d0e301dffb35d343499a1d8ae92c1b6c0647aa4d27b913982fe4b32f0feb3cb`;
the historical receipt has
`7f21f097a758b7c3be10ede0a33ec1c58437dd5fccffc7bbb45b6a24d6c9a6dc`.
The exact wheel and all four installed Torch component identities still match.

The explicit adapter preserves every native assertion and changes only the two
full-report comparison sites. It first requires the actual receipt digest to
match the supplied installation file, requires the historical digest to match
its pinned value, and requires that this is the only remaining report
difference after the original source/ELF rebinding. Both raw reports are saved.
Any other difference fails. The unchanged original verifier and the adapted
bytes are retained in each run directory. `replay_spatial_relocated_v1.py`
preserves the exact adapter used by the first two runs; the later version also
records the reference environment explicitly.

Under the host's default MKL environment, both oneDNN modes pass all FMA
comparisons after this receipt relocation. The nested unchanged PR102 spatial
verifier then fails at its Torch slow-convolution fixture assertion, before
spatial native comparison. `replay-v3-mode0/`, `replay-v3-mode1/`, and their
stderr files preserve those failures.

The separate reference probes identify the difference:

| MKL setting | Six bias-order discriminator fixtures |
| --- | --- |
| Unset; MKL verbose reports AVX-512 SGEMM | Historical post-bias words |
| `MKL_CBWR=AVX2` | Historical post-bias words |
| `MKL_ENABLE_INSTRUCTIONS=AVX2` | Historical post-bias words |
| `MKL_CBWR=SSE4_2` | Historical pre-bias words |
| `MKL_CBWR=COMPATIBLE` | Historical pre-bias words |

The agreement-control fixture agrees under every setting. The broader default
probe observes both batch sizes 1 and 2 with oneDNN enabled and disabled.
`ATEN_CPU_CAPABILITY=avx2` alone does not select MKL's accumulation behavior.
`slow-reference-default.stdout` includes the actual MKL verbose trace; it is
deliberately retained as stdout rather than mislabeled as JSON.

## Explicit compatibility-profile replay

Both `replay-v3-compatible-mode0/` and `replay-v3-compatible-mode1/` pass the
complete original PR117 native assertions with `MKL_CBWR=COMPATIBLE` declared
before Torch initialization. Mode 0 leaves the oneDNN ISA cap unset; mode 1 sets
`ONEDNN_MAX_CPU_ISA=AVX2`. The nested historical spatial replay removes that
oneDNN cap exactly as its original verifier requires, while retaining the
declared MKL setting. Each mode executes:

- 90 FMA cases and 1,800 bit-exact native words, including alternate-mode
  counterexamples and original refusal controls;
- all 3,534 historical spatial native frames, 14 spatial cases, 20 AD cases,
  and 257 exceptional-gradient runs;
- eight mixed convolution/square/pool pipelines in one native process, with
  separate physical storage/version owners and zero final non-page live counts.

The complete FMA and spatial reports match their historical reports after only
the recorded candidate identities and installation receipt relocation. These
passes qualify the declared compatibility profile for this exact image. The
default-reference failures remain open evidence. Full PyTorch qualification is
false in every replay receipt.

```bash
MKL_CBWR=COMPATIBLE "$TORCH_PY" -I -B \
  validation/unified-spatial-20261204/replay_spatial_relocated.py \
  --repo "$PWD" --binary "$COMBINED813_ELF" --source "$COMBINED813_SOURCE" \
  --spatial-base "$NEW_SPATIAL_INPUTS/bias-first-build/heptatorch" \
  --slow-base "$NEW_SPATIAL_INPUTS/slow-build/heptatorch" \
  --baseline "$FROZEN775_ELF" --wheel "$TORCH_WHEEL" \
  --install "$TORCH_INSTALL_REPORT" --mode 0 --output "$NEW_REPLAY_OUTPUT"
```

Use a fresh output directory and a fresh Python process for mode 1.

## Independent F64 rounding observation

`probe_f64_rounding.py` exercises the actual locked Torch reference, including
rank-zero and vector lengths 1, 2, 3, 4, 7, 8, 16, 17, 31, 32, and 33. Its 480
cases cover trunc/floor/ceil/frac and ten raw words containing signed signaling
NaNs, quiet NaNs, negative zero, and infinities. Input storage is checked for
mutation. The report binds Torch and GLIBC/libm component hashes.

For example, trunc/floor/ceil quiet `7ff0000000000123` to
`7ff8000000000123` and preserve its payload; the signed counterpart behaves the
same way. Scalar and vector results agree. The separate executable probe
reproduces the original 480-case JSON byte for byte, recorded in
`f64-rounding-reproduction.json`. This is reference evidence for the corrected
combined F64 helper; the probe itself executes no native candidate.

```bash
"$TORCH_PY" -I -B validation/unified-spatial-20261204/probe_f64_rounding.py \
  --output "$NEW_F64_OBSERVATION"
```
