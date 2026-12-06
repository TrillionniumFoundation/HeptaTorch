# Native Half abs on direct strided views

Command `3/26` now executes F16/BF16 `abs` on every admitted no-gradient
rank-zero through rank-four layout within the existing 32,768-element
operation budget. Native HIA reads actual aliases, selects output layout,
allocates independent Storage/Version objects, computes values and manages
ownership. Supported inputs include nonzero offsets, gaps, zero-stride
broadcasts, overlapping views, dense axis permutations, singleton dimensions
and empty views with element offsets through `INT64_MAX`.

`native_half_view_abs` uses the existing checked tensor addressing and
`integer_pointwise_layout`. The unary iterator supplies the fresh output as
its second operand to `half_mul_inner_extent`, preserving the actual scalar
input plus contiguous output vector route. The existing `half_neg_value`
selects the locked AVX2 vector/scalar NaN behavior; clearing its sign bit
produces absolute values. Finite values, infinities and either signed zero
have exactly their input magnitude bits. F16 scalar NaNs are quieted, BF16
scalar NaNs use `0x7fc0`, and full vector segments preserve magnitude payloads.

The extension wraps the complete previous unary dispatcher and selects only
Half dtype inputs with operation 26. All other operator bodies remain
unchanged. `apply_extension(parent)` validates twenty exact native dependency
bodies, rejects collisions and proves the complete source inverse. It adds
two functions. The standalone composition contains 865 functions in sixteen
translation units.

## Actual qualification

The complete standalone coordinator passed **336 cases, 299,620 elements and
7,386 physical wire frames** against the repository's exact CPU Torch oracle,
with AVX2 and one thread. All eleven reference provenance checks passed.
Both complete 65,536-word Half encoding sets ran on vector inputs and on
gapped inputs taking scalar arithmetic paths. An additional independent
magnitude-bit check passed on 280,582 finite/infinite output words.

The original 72 direct-view requests were replayed on the actual old native
image: twelve retained successes and sixty original scope refusals. All
seventy-two requests have actual numerical, layout and ownership successors
on the new image. Their inputs and old outcomes remain in the new run.

Every new numerical case checks physical and logical bytes, shape, strides,
dtype, independent output Storage/Version, unchanged input, view survival
after root release, output survival after all inputs are released, stale
handles and successful-prefix rollback. Additional controls include:

- Two backing-storage mutations with shared Version propagation, unchanged
  earlier outputs, changed new outputs and failed-prefix rollback.
- Two real allocation refusals under `RLIMIT_AS`, unchanged owners and
  successful recovery of the identical request after restoring the limit.
- Two original over-budget refusals at 32,769 elements, including mutation
  rollback.
- Supported I64/F64 abs fallbacks and the inherited F64 broadcast refusal.
- Forty-three source rejection controls and preservation of an independent
  native addition.

Two cold builds reproduce all sixteen native objects and the complete ELF:

| Item | SHA-256 |
| --- | --- |
| Source | `cea240f539f128c18cbc59e8fdf729008bb492dafa35fc32a99a4d0e670dba96` |
| ELF | `dcf60fbe86720f6e69ae558be76fa30eb749c7d4ecee22ee9e5a522718d44922` |
| Actual old source | `b115917ebc3907e902fffa7a4bd41b4a53063720e1e533861d5195e3b8f26995` |
| Actual old ELF | `726f170d044d54aafcf0b98c119d79cf50e6bce147c4f2ff0da4ad056822bcad` |

[The execution record](execution.json) binds the actual reports. The first
full invocation remains failed: a new regression incorrectly expected F64
abs to accept a broadcast alias. The corrected observer retains the actual
scope refusal and checks the supported dense F64 result. The native source
and numerical comparisons were unchanged; the corrected coordinator ran
again from cold builds. The original failing process streams and exact
executed observer are retained separately.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/half_view_abs/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/half-view-abs-run
```

The coordinator cold-builds the old predecessor and the candidate twice. Its
final gate requires every case, original outcome and control. `--minimal`
on the independent observer is diagnostic and cannot establish a complete
pass. A shared composition may call `qualify.run(args, source_admission=...)`
only with whole-source admission and the actual standalone predecessor build.

This is bounded CPU forward support. Half differentiation, other backends,
the remaining complete PyTorch declarations and canonical runtime adoption
retain their separate implementation and qualification requirements.
