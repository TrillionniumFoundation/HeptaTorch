# Typed backward IEEE regression

Run the actual native implementation against an independent IEEE calculation:

```sh
python3 -I -S -B tests/typed_backward_ieee_v1/run.py \
  --binary /absolute/path/to/heptatorch --output /new/output/directory
```

Add `--torch-python /absolute/path/to/venv/bin/python --require-torch` for an
isolated actual PyTorch reference and native differential. The reference locks
CPython 3.12, `torch==2.15.0+cpu`, source revision
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, actual AVX2 dispatch and one thread.
Import, version, execution and numerical failures fail the regression. There is
no fallback. Without that option, `actual_torch_executed` and
`torch_differential_passed` are explicitly false.

The 52 cases include all 65,536 raw16 values for both Half/BFloat16 and both
backward opcodes. Forty cases cover counts 1, 2, 15, 16, 31, 32, 33, 63, 64,
and 65, offset/stride-2 seeds, ranks 5/64, NaN payload priority, signaling NaNs,
opposite infinities, overflow and signed zero. Eight cases explicitly migrate
the old NaN/Inf refusal inputs, preserving their original geometry and data.
Each case executes four backward calls, including one after releasing the
public leaf and intermediate view handles. The final public gradient is also
read after the last view is released.

Every gradient word, NaN/Inf/zero class and Version is checked. The reference
uses actual `Tensor.backward`; independent Python arithmetic adds a separate
native check. The runner reuses the frozen original wire and Owner transport,
saves request/response frames and records executable and producer identities.

## Frozen finite-domain migration

Keep the original 136/148 corpora unchanged. These zero-based indices are now
explicit success cases in this successor regression:

| Corpus | Half Inf / NaN | BFloat16 Inf / NaN |
| --- | --- | --- |
| 220, 136 cases | 125 / 126 | 133 / 134 |
| 221, 148 cases | 135 / 136 | 143 / 144 |

The other 12 refusal cases in each corpus retain their existing expectations.
Run the finite-domain regression alongside this package; this package does not
replace its geometry, alias, Version, retained-graph and ownership checks.
Passing this package does not imply full PyTorch contract coverage.
