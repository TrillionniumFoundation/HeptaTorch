# Exact nontrivial F64 unary-input matmul tests

The drivers import the original `f64_unary_input_matmul_v1/reference.py` and `f64_partial_matmul_v1/native.py`. Their `execute` functions and exact comparisons are unchanged. Only the case population and explicit runtime identities vary. Every case creates one differentiable unary input, multiplies by an identity matrix, checks three backwards with retained gradients and clearing, holds previous gradient objects, rejects a fourth backward after graph release, and audits complete Owner lifetime.

`cases.json` contains 92 cases for exp/log/sigmoid/tanh at 1, 4, 8 and 16 elements. It includes nonzero fractions, positive and negative finite values, large magnitudes, signed zero, smallest normal values and subnormals. Log inputs stay positive and unary forward values stay finite; the smallest log input has an infinite derivative, which is still compared exactly. The baseline report preserves four real tanh(0.5) last-bit failures.

`tanh-z0-boundaries/cases.json` contains 153 cases: 144 scalar inputs and nine 16-element groups. These cover all public table intervals, both signs of every exact boundary and its two adjacent binary64 words, interior points, signed zero, min-normal/subnormal and max-finite values. `tanh_boundaries.py` reproduces the literal population without importing PyTorch or reading expected outputs.

The accepted standalone Z0 HIA image passes both complete populations: 245 cases, 22,785 frames, 45,570 complete Owner endpoints. Original fixed Torch provenance passed all 11 checks. The raw failing baseline, unchanged fixed reference and complete accepted native records remain separate.

```sh
ATEN_CPU_CAPABILITY=avx2 <fixed-python> -I -B reference.py \
  --oracle-repo <fixed-oracle-repository> --output <new-reference-directory>

python3 -I -S -B native.py \
  --build <native-build-directory> --identity standalone2859-tanh-z0.json \
  --reference <fixed-reference.json> \
  --support <repository>/tests/f64_clone_input_matmul54_native_v1 \
  --output <new-native-directory>
```

For the 153-case population, add `--population <this-directory>/tanh-z0-boundaries` to both commands. For an integrated successor, supply its separately verified source/native/function-count identity. The exact comparison function does not need adaptation. Native execution uses isolated Python with site packages disabled and never imports Torch.

The separate `tanh-nonfinite` population checks positive infinity, negative infinity and the canonical quiet NaN at the same four sizes. All 12 cases passed on the same native executable, with another 1,116 frames and 2,232 complete Owner endpoints; its fixed reference also passed all 11 original provenance checks. Combined declared scope is 257 passing cases, 23,901 frames and 47,802 complete Owner endpoints. Its Python JSON fixture uses `Infinity`/`NaN` literals accepted by the existing Python driver. It does not represent arbitrary NaN payloads or signaling NaNs.
