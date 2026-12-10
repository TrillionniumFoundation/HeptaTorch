# CELU implementation gap and fixed reference study

This is a source audit and a fixed PyTorch reference study. It executes no native
CELU implementation and grants no native qualification. The actual inspected
1,083-function aggregate is `c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214`.

## Actual dispatcher evidence

Complete unary, parameterized-unary and reverse-mode dispatcher bodies are
preserved with byte hashes. An additional scan of 333 production HIA files,
excluding historical evidence directories, found no CELU, GELU or RReLU function
definitions. This does not declare the full PyTorch activation surface complete.

These operations already have explicit native forward/backward routes:

| Operation | Command-3 selector | Graph |
| --- | ---: | ---: |
| Parameterized Hardtanh | 65540 | 61 |
| Parameterized LeakyReLU | 65541 | 62 |
| Threshold | 65542 | 63 |
| Hardsigmoid | 65543 | 64 |
| Hardswish | 65544 | 65 |
| ELU | 65545 | 66 |
| Hardshrink | 65546 | 67 |
| Softshrink | 65547 | 68 |
| SiLU | 65548 | 69 |
| Softplus | 65549 | 70 |
| LogSigmoid | 65550 | 71 |
| Softsign | 65551 | 72 |
| Tanhshrink | 65552 | 73 |
| Mish | 65553 | 74 |
| GLU | 65554 | 75 |
| SELU | 65555 | 76 |

PReLU source uses 65556/77 and nan_to_num source uses 65557/78; their final
combined native qualification remains pending. ReLU, sigmoid and tanh also
exist in the earlier unary dispatcher. No existing PASS is transferred here.

## Fixed target and observed semantics

Target commit: `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Complete
native_functions.yaml and derivatives.yaml were fetched at that commit and their
Git blob SHA-1 values independently recomputed. The frozen Activation.cpp,
CPU Activation.cpp and CPU Elu.h have separate complete-byte target provenance.

Forward rejects both signs of zero alpha and computes its reciprocal in F64.
Backward uses `1.0 / alpha.toFloat()`; do not cache one reciprocal for both.
CPU coefficient conversion rejects finite values outside F32, but accepts an
already infinite or NaN value. Thus the smallest F64 subnormal alpha is accepted
because its double reciprocal is infinity, while F64 minimum-normal alpha is
rejected because its reciprocal remains finite outside F32.

The first study observed 1,360 cases: 1,056 arithmetic and 304 layout cases.
There were 1,096 complete successes and 264 actual forward refusals. Each
successful output and direct gradient was compared word-for-word, including
zero signs and NaN payloads, and stride-for-stride with the explicit target ELU
decomposition. Eleven reference provenance checks and 12,567 installed members
passed before and after execution. All raw inputs, outputs and checker source
are retained. The installed oracle and target are not assumed globally equal.

Direct gradients had Version 0; first leaf gradients had Version 0 or 1, and
second leaf gradients Version 1 or 2, according to the actual layout/copy path.
The study includes raw F64 boundaries, negative alpha, special F32 input/seed
words, vector/tail lengths, rank 0-4, gaps, offsets, transpose, singleton,
zero-stride, channels-last and empty layouts. Its PASS is reference-only.

A separate 128-case supplement extends every raw-alpha boundary to scalar and
three empty layouts. It observed 96 successes and 32 forward refusals. Empty
tensors still perform both checked parameter conversions. The original observer,
checker and custody code are byte-identical; only the supplemental specifications
function differs, with a complete source inverse retained. The original 1,360-case
study is unchanged.

## Separate forward and backward reciprocal boundaries

An additional 112-case study fixes neighboring F64 values around both signs of
`1/F32_MAX`, `2^-128`, their midpoint and the F32 rounding midpoint. Scalar and
three empty layouts are all included. It observed 40 forward refusals, 40
successful forwards followed by backward refusals, and 32 complete successes.
Every backward refusal matched the explicit ELU backward exception type and
message. Complete input, output and seed values and metadata were unchanged by
the failed backward, and the leaf gradient remained absent.

For example, raw alpha `0x37f0000010000010` has a forward reciprocal that converts
to F32 maximum. Rounding that alpha to F32 first yields `2^-128`; its backward
reciprocal is the finite F64 number `2^128`, which overflows checked F32 conversion.
The negative counterpart is `0xb7f0000010000010`. Neither case may be rejected
prematurely in forward. The immediately larger F64 value above the relevant F32
rounding midpoint, raw `0x37f0000040000001`, succeeds in both directions.
The original 1,360 and 128 cases and their source files remain unchanged.

A separate 12-case priority study applies the critical positive and negative
alpha to scalar and empty input, with no mutation, saved-input mutation or
output-only mutation. All forwards succeed. The four saved-input mutations
raise the saved-tensor Version error before reciprocal overflow. The other eight
raise the backward coefficient-conversion overflow. Every failed backward leaves
the complete pre-backward public tensor snapshots unchanged and the leaf
gradient absent. This fixes error ordering; it does not license an unconditional
backward preflight conversion ahead of saved-version validation.

Both supplements independently passed all eleven oracle provenance checks and
all 12,567 installed members before and after execution. Their complete original
source inverses, raw parameter words, observations and authoritative process
records remain separate. All four studies are fixed-reference observations;
none executes or qualifies native CELU.

## Pinned implementation source material

The complete target native_functions.yaml has SHA-256
`dd78cc3d4095976ef4d2d25ae3507313a02e0b4fd073a49735b1380709896d73`;
target derivatives.yaml has
`4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c`.
The retained primary-kernel snippet record contains the CELU wrapper, scalar and
vector ELU forward/backward, the complete CPU Elu.h and the target derivative.
Its SHA-256 is
`0a1e431fcd00f2948e07cf813c44403b1bf5c161f1ca7dcaa3511b6abe33db1c`.

The existing scalar negative-domain transcription cites the retained
`glibc243-sysdeps_ieee754_flt-32_s_expm1f.c`, SHA-256
`6893ad907b37578817e40742665d7d18929aee8e6481df83d67abf39210c2074`.
The complete retained SLEEF source is pinned at commit
`5a1d179df9cf652951b59010a2d2075372d67f68`, file SHA-256
`726d962aaa9cfb0b1696122f4d26765495491c0cbc26c084c899704de46b2f5c`.
These are concrete source locators, not a claim that an arbitrary libm version
or the full target and installed reference commits are interchangeable.

## Independent implementation path

Reuse ELU allocation, unary TensorIterator output layout, early view refresh,
Saved-input handling and `native_parameterized_elu_incoming_layout`. Preserve raw
alpha in a scalar parameter slot; do not use Storage/Version descriptor fields.

The existing forward word function's `value` argument is unused: passing scaled
input in that slot does not implement CELU. New word kernels must preserve the
unscaled branch condition and the original coefficient multiplication order.

Negative alpha creates positive exponential arguments. Existing ELU vector
helpers force negative range-reduction exponents; scalar expm1 saturates large
absolute arguments to -1. These helpers cannot be reused indiscriminately.
`native_softplus_phase_exp` already dispatches scalar input to `expf` and vector
input to the appropriate positive/negative exp helper. It is the first reuse
candidate for backward exp. Positive-domain expm1 still needs explicit scalar and
vector implementations or proved extensions, including cancellation and overflow
boundaries. `native_hardtanh_bound_convert` implements the needed checked scalar
conversion, including the distinct finite-overflow and infinity/NaN cases.

No CELU cold build is started. Native numeric gates, mutation/retain/repeat,
whole-Owner rollback, allocation refusal/recovery and independent complete
physical/numerical replay remain required on the eventual CELU image.
