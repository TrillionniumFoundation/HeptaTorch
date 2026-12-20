# Nine top-level Tensor functions: prepared transport entry

This isolated candidate adds `neg(input)`, `relu(input)`, `sqrt(input)`, `exp(input)`, `log(input)`, `sigmoid(input)`, `tanh(input)`, `clone(input)`, and `matmul(input, other)`. Each validates Tensor arguments and delegates to the corresponding existing Tensor method. Negation and matrix multiplication delegate to the existing Python operators. There is no numerical implementation or Torch fallback in this layer.

The current signatures expose the existing native method domains. They do not add `dtype`, `out`, `memory_format`, Python scalar conversion, batch broadcasting, or additional native dtype/shape support. A native refusal remains a refusal.

Only the new `_functional_ops.py` module and the additive `exports.fragment.py` need integration. The isolated binding copy comes from the frozen scalar-view peer harness. Its original six files remain exact except for appending that fragment to its own `__init__.py`. ROOT's functional-reductions directory and main files were not modified.

## Frozen numerical scope

The 11 cases comprise seven F32 elementwise operations, F32/F64 dense transpose clones, and F32/F64 2-by-3 times 3-by-2 matrix products. Every case has an explicit incoming seed, independent forward and input-gradient expectations, retained output-gradient checks, seed/input preservation, and native audit/clean terminal checks. Clone additionally checks strides and distinct storage.

The reference is independent mathematics: Decimal precision 80 for exponentials/logarithms and their derivatives, and exact rational arithmetic for matrix products and copy gradients. ReLU at zero uses the documented minimum-norm convex subgradient 0. No Torch oracle was run.

F32 elementwise tolerances were fixed before native execution at relative 4e-6 and absolute 2e-7 for these finite values. Copy and the small-integer matrix products require exact equality. The full inputs, formulas, decimal references, and tolerances are in `freeze_matrix.py` and `matrix.json`; no native result determines an expected value.

## Execution state

Prepared source and fixture only. No native binary was executed, no compiler was run, and no performance, source33, default-runtime, global ownership, or complete-PyTorch qualification is claimed. The separate frozen scalar reduction-to-view eight-case regression has priority when its new image arrives.

A later actual run must specify a binary and its entire SHA-256:

```sh
python -I -S -B execute.py --control NEW_CONTROL -- \
  python -I -S -B run.py --binary EXACT_BINARY --sha256 EXACT_SHA256 \
  --matrix-sha256 EXACT_MATRIX_SHA256 --output NEW_ACTUAL
```

## Primary semantic references

The checked PyTorch API references define negation, square root, exponential, natural logarithm, hyperbolic tangent, clone's default dense transpose layout, and matrix products. Logistic sigmoid is defined by the official expit reference. The reference notes and exact URLs are in `source-contracts.json`. These documents define comparison semantics, not evidence that this candidate has executed them.
