# Independent F64 rank-N gradient regressions

This additional 16-case population exercises the F64 tracked `as_strided` path
at ranks 5 and 64. It preserves the original frozen32 and audit8 suites and uses
an independent exact rational scatter calculation for finite dyadic seeds.
Each partial scatter sum and accumulation must be exactly representable in
binary64. The native result is compared as all eight bytes per element.

The cases cover dense, transposed, offset/gapped and overlapping geometry;
three backward calls with different explicit seeds; a released intermediate
public view; a strided seed whose public storage parent has been released;
clearing both leaf and retained gradients while earlier aliases remain live;
and a real value-dependent multiplication edge invalidated by native mutation.
Seeds include values separated from integers by `2^-40`, `2^-500`, the smallest
positive binary64 subnormal, and signed zero. These distinguish F64 arithmetic
and transport from a hidden F32 conversion.

The original frozen32 Torch observations establish that repeated leaf
accumulation preserves the public gradient object while a retained nonleaf
gradient obtains a new object. The extra cases check old retained aliases,
Storage and Version independence, input/seed preservation and explicit public
handle revocation. They do not claim new upstream numerical coverage from a
fresh Torch execution. The mathematical expectations are limited to the
explicit finite test inputs.

Run with the exact candidate image and its matching client:

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_regression_r41_v1/run.py \
  --client /absolute/candidate/client \
  --binary /absolute/candidate/native/heptatorch \
  --expected-image-sha256 EXACT_IMAGE_SHA256 \
  --output /absolute/absent/regression-output
```

All 16 cases run by default. `--case` selects an explicitly reported diagnostic
subset; a subset is never presented as the complete population. Every case has
an independent native process and a second complete saved-wire replay. Runtime
refusals and failed assertions remain in `cases/*/result.json` and the final
report. Unsupported scenarios therefore remain visible failures. The runner
uses the client's ordinary public API, retains complete request/response bytes,
requires clean process completion, audits before and after explicit cleanup,
and checks that every wrapper-owned public handle is revoked.

The runner deliberately holds its wrappers until explicit release so that old
gradient alias checks and cleanup are deterministic. It does not infer Python
garbage-collection behavior from those observations. Wire replay checks
deterministic native execution; it is not a second numerical oracle. No runtime
default, compiler limit or full-PyTorch acceptance requirement is changed.
## Signed-zero expectation correction

The current driver preserves the sign of a copied first gradient. The original
driver in commit `9c628495` converted nonoverlapping scatter values through
`Fraction` and added a positive-zero initializer to a leaf whose gradient was
absent. Both operations incorrectly erased copied negative zeros.

[ORACLE_CORRECTION.json](ORACLE_CORRECTION.json) binds the correction to the
fixed upstream `as_strided_backward` and `AccumulateGrad` source definitions,
the complete previous driver identity and the triggering diagnostic. The
sixteen cases, seed values and exact eight-byte comparisons are unchanged.
No current Torch execution is claimed for this source-based correction.

