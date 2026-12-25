# Public I64 Heaviside client successor

This independent client successor adds `Tensor.heaviside(values)` and
`heptatorch.heaviside(input, values)`. Both arguments must be live Tensor
objects from one session, with untracked int64 dtype. The wrapper checks the two
Tensor argument types and delegates to the unchanged `_i64_binary(150, 7, values)`.
It does not compute numerical results in Python. The original metadata, dtype,
no-grad, same-session, broadcasting, native error and result-wrapper behavior
remain in that existing path.

The complete patch adds 789 bytes across exactly three files. All other eleven
files remain byte-identical. The optional profile's frozen baseline 9bf client14,
its native binary, the default main800 files, and all HIA source remain unchanged.
Consumers must explicitly materialize and use this successor client14; it is not
valid to relabel its three different files as the old profile client identities.

## Supported and unexposed interfaces

Supported: the method and top-level function with two untracked int64 Tensor
operands, positional or named arguments, and the native broadcasting rules.
Negative input yields zero, zero input selects the corresponding int64 values
operand, and positive input yields one, through the existing native action7.
Python scalar arguments, floating-point and Bool dtypes, autograd, `out=`, and
an in-place Heaviside method are not exposed by this increment. A non-Tensor
argument raises TypeError rather than returning the operator-only NotImplemented
sentinel. Original native exceptions remain unchanged.

## Exact source basis

Five whole PyTorch source files are retained at fixed commit
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. The public schema and CPU kernel are
recorded in source-contract.json. The existing real reference population uses
the separately fixed d0f2af8b66b20da4baa50644c0cd3f887a2eae2e wheel; no whole-source
equivalence between those versions is asserted.

## Executable finite SOURCE entry

From the exact repository root, use actual CPython3.12:

```sh
python3.12 -I -S -B continuation/public_heaviside_i64_v1/apply_client.py \
  --mode run --repository /absolute/repository \
  --input /absolute/repository/continuation/public_heaviside_i64_v1/input.json \
  --input-sha256 34f60377fecf1fc95b1f42a9e5ed5943582d50534c0b43bb8ecb3fe84b32a503 \
  --output /absolute/fresh-output
```

The output must be fresh and outside the repository. Repeat with `--mode read`
and the same output for a complete independent readback. Both paths whole-read
the 29 fixed dependencies (22 Python files, 1,849,091 bytes), derive every byte of
the final14, execute the finite19 CPython call-boundary controls, and compare the
complete saved report. Fourteen client files plus REPORT.json are the successful
output roster. Failure preserves FAILURE.json and does not grant qualification.

The SOURCE command recorder is restricted to these19 controls. It checks the
real metadata and encode call interface, public type/session/dtype/no-grad
refusals and original native-error propagation. It neither imports Torch nor
computes tensor results nor executes HIA.

## Validation status

The hosted review whole-read30 files (including input), checked105 assertions,
and verified all three complete forward/inverse routes, all eleven unchanged
files, all five official whole-source carriers, and the explicit source-only
boundaries. The independent peer checked the full three-file delta and the
Recorder/metadata/encoder interface.

Actual CPython SOURCE execution and actual public Heaviside Torch/native numeric
comparison remain pending. The separate finite functional entry will reuse the
existing52 operand cases for both method and function, without changing their
original reference or stopped-process/Owner gates. Neither prior raw Heaviside
results nor the optional profile build label grants this new public API a
numerical qualification.
