# Half unary consumers of direct strided views

This module repairs three native HIA functions: `half_neg_tensor`,
`typed_relu_tensor`, and `opt_in_half_round`. Each replacement changes exactly
one argument of `half_mul_inner_extent`: its second iterator operand is the
fresh output, rather than a second copy of the input. The shared iterator,
arithmetic, NaN conversion, allocation, ownership and public dispatch code are
unchanged. No functions are added.

## Actual predecessor differences

The source-bound 869-function predecessor was executed on F16 and BF16 direct
aliases. Its 168-case minimal matrix had 56 exact-word differences in ReLU and
neg. Adding the existing Half rounding extension produced an unmodified
870-function image; its 392-case matrix had 74 differences, including 18 BF16
frac differences. All input aliases and output ownership checks passed.

For a length-32 stride-zero view of a signaling NaN at element offset 7:

| Dtype | Operation | Input | Predecessor | Actual Torch |
|---|---|---|---|---|
| F16 | ReLU | `0x7c01` | `0x7c01` | `0x7e01` |
| F16 | neg | `0x7c01` | `0xfe01` | `0xfc01` |
| BF16 | ReLU | `0x7f81` | `0x7f81` | `0xffff` |
| BF16 | neg | `0x7f81` | `0x7fc0` | `0xff81` |
| BF16 | frac | `0x7f81` | `0x7fc0` | `0xffff` |

The old binary iterator helper rejected a vector segment when both supplied
input strides were zero. A unary broadcast still has a contiguous output
operand. Passing that output describes the actual unary iteration and selects
the observed vector-versus-tail NaN rule without changing the numeric kernels.

## Qualification

The repaired standalone source contains 870 functions in 16 native units:

- Source SHA-256: `f0299461b662b871465bbdbcc3223bb344f154630cd2c3304e8f16ede66ecaed`.
- Native SHA-256: `9594beb9e04f8321f625781204301afa5d62630fe3d3572ce38b9fe5c6dc66f7`.
- Two cold builds reproduce the complete source, all 16 object files, and ELF.
- 2,184 exact physical and logical comparisons pass for neg, ReLU, trunc,
  floor, ceil, frac and round: 258,594 elements across both Half dtypes.
- The matrix includes rank 0–4, offsets, gap/broadcast/overlap, dense axis
  permutations, vector boundaries, empty offsets through `INT64_MAX`, and every
  NaN encoding in contiguous and gapped views.
- Six broadcast mutation controls verify shared native/Torch versions, changed
  input reads, unchanged existing outputs, and rollback after a failed suffix.
- Six real allocation refusals preserve the owner and recover with the exact
  same request after restoring the process address-space limit.
- F64 ReLU on a broadcast signaling NaN and I64 ReLU retain their behavior.
- Nine native transports complete with clean EOF and no remaining tensor owners;
  the complete run contains 9,480 wire frames.

The independent reference is the repository's pinned official CPU Torch with
AVX2 and one thread; all eleven provenance checks run before comparison. Raw
reference inputs, reference outputs, native physical and logical reads, and
every request/response stream are retained. Source-only checks are never counted
as native numerical execution.

Run from the repository root:

```sh
python3 -I -S -B tools/current_runtime/half_view_unary/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/output
```

`project.apply_extension(parent)` accepts the existing three kernel bodies and
pinned dependencies, preserves all unrelated functions, and proves the complete
source inverse. It composes after the independent Half square/reciprocal repair
on the 884-function shared candidate. `qualify.run(args, source_admission=None)`
has a single main invocation so integration can bind the shared source without
changing any observation or expected values.

`abs_probe.py` separately executed 72 direct-alias cases on the unmodified
884-function candidate: 12 accepted cases matched Torch and 60 returned the
existing scope refusal with unchanged owners and mutation-prefix rollback.
Those refusals remain an explicit Half abs capability gap. This module does not
claim complete Half abs support, complete PyTorch support, or canonical runtime
credit.
