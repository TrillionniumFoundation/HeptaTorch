# Legacy F64 trunc signaling NaN repair

The active legacy command `(3, 19, tensor)` preserved signaling NaNs in both the
common2019 and combined2035 native images. For example, input
`0x7ff0000000000001` produced the same signaling word. Actual pinned CPU Torch
2.15.0+cpu produces `0x7ff8000000000001`: it sets the quiet bit while retaining
the sign and payload. Legacy floor and ceil already matched that result.

This module corrects that public route in native HIA. It replaces
`opt_in_round_f64_word` with a small wrapper and retains the entire previous
function body, with only its symbol renamed, as
`f64_rounding_nan_previous_word`. The wrapper calls the inherited function and
sets the quiet bit only when operation 19 returns a NaN. Finite words,
infinities, signed zeros, already quiet NaNs, and all other operation results
retain their inherited bits. The helper also participates in the existing frac
implementation, so the native qualification checks trunc, floor, ceil and frac.

## Composition

```sh
python3 -I -S -B tools/current_runtime/f64_rounding_nan_v1/compose.py \
  --parent build/extensions2035/aggregate.hepta \
  --output build/f64-rounding-nan2036
```

The default parent is the complete combined2035 source, SHA-256
`f6e1717ea1c350e843e800a4283362e6fcb73a3d99375fad1894b7f673cbedc2`.
The resulting 2,036-function source is
`142453196def52ef9245d16f68244ffcc0e420d9d6247b65888b8a6c04fe58b1`.
This composition was admitted but was not separately compiled or executed.

For another fully known composition, pass its complete
`--expected-parent-sha256`. The composer requires the exact inherited scalar
body, proves the complete inverse back to the supplied parent bytes, and checks
that only one inherited function changes and exactly one alias is added.
Dispatch, geometry, allocation, ownership and autograd bodies remain exact.
The output contains `aggregate.hepta` and `source-admission.json`.

The unified `tools/current_runtime/rankn_extensions_v1/build.py` launcher can
compose this module last with `--legacy-f64-rounding`. On the chain2414 base,
rank-N rounding and mixed-dtype join bring the source to 2,430 functions, and
this repair brings it to 2,431.

## Actual native qualification

The complete legacy suite passed on that integrated 2,431-function image:

| Identity | SHA-256 |
| --- | --- |
| Complete HIA source | `dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d` |
| Native ELF | `2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2` |

The gate made 368 public legacy calls over 92 fixed recipes and compared 68,960
elements bit for bit against actual Torch. It checked complete output geometry,
physical storage, logical bytes, independent Storage/Version ownership, input
immutability, output survival after input release, and full reclamation. All
104 invalid/stale/late-transaction refusals preserved the complete Owner bytes
and pointer. The run covered 849 frames and seven clean native process sessions.

See [the test README](../../../tests/f64_rounding_nan_v1/README.md) for commands
and [qualification.json](../../../tests/f64_rounding_nan_v1/qualification.json)
for the compact source, executable, reference and result identities. Numerical
expectations are actual observations from the fixed CPU wheel, using AVX2 and
one thread. No Python or Torch executes tensor operations inside the native
candidate.

The checked input domain is CPU F64, no autograd, contiguous zero-offset
tensors of ranks 0–4, including empty tensors. This repair does not extend the
existing legacy admission domain or promote a new default runtime. The broader
PyTorch rewrite remains incomplete.
