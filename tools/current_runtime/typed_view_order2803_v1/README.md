# Native F32 reduction order for typed zero-stride views

The 2803 HIA implementation exposed a real Half backward mismatch: a repeated
five-element view reduced `[65504, 2^-14, -65504, 2^-14, 2^-14]` to `2^-13`,
while the pinned PyTorch CPU implementation returned `2^-14`. This successor
changes the native accumulator order and closes that reproduced defect.

The HIA implementation follows the fixed x86 AVX2 CPU reduction order:

- Scalar row reductions use four independent lanes, place the remainder into
  lane zero, then merge lanes in order.
- Each lane uses four accumulator levels, with carries after groups of 16,
  256 and 4096 inputs. The admitted 262144-element bound keeps the upstream
  level power equal to four.
- A contiguous Half/BFloat16 reduction loads sixteen values as eight promoted
  F32 pairs, preserves the four-way vector order, accumulates the scalar tail
  first and then merges the eight vector lanes.
- Non-contiguous reductions retain the upstream outer-row grouping and its
  scalar or vector remainder order. Each output is cast to its storage dtype
  once after the F32 reduction and the zero-initialized output accumulation.

The production numerical path consists entirely of HIA functions and the
resulting native machine code. Python composes the source, cold-builds it and
observes its execution; it does not compute the native result.

## Actual validation

The exact new source is
`6a1c5ef34ed6717265e69d6f7826238bbfa2a7bf7fe78328dd9e20497360dfe4`.
The exact ELF is
`7731d30f06ad9986c12d6a95235b7e78e4e668f6c795ebdff537dfa11013fb3c`.
The cold build completed all 54 object compilations and the native link. No
previous object files were reused. The composer verifies all 2810 HIA
functions, keeps 2802 original function bodies byte-identical, preserves the
entire replaced accumulator body as an alias, and reconstructs the complete
2803 parent source including all nonfunction bytes.

| Fresh native population | Cases | Backwards | Protocol frames | Complete Owner observations |
| --- | ---: | ---: | ---: | ---: |
| Independent zero-axis stress | 120 | 360 | 3840 | 13080 |
| Inline view/retained-clone lifecycle | 216 | 648 | 8964 | 32400 |

Both populations passed with exact reference value bits and gradient versions,
old gradient references, retained gradients, clears and final ownership checks.
The expanded stress population includes ranks 1 through 4, all axis positions,
extents 3/4/5/7/17, offsets, non-unit trailing dimensions, cancellation,
signed zeros, Inf, NaN payloads and overflow. The 216-case population includes
scalar through rank-4 views and clone depths 1 through 3.

Each population independently read all actual cold artifacts before and after,
recomposed the complete source, and checked every captured producer input.
All reference and native subprocesses completed with zero exit status, both
streams at EOF and empty stderr. Across the two populations, the native
observer read 31556739456 logical Owner bytes. These finite tests pin the three
loaded PyTorch files; they do not claim a full private-prefix qualification.

An independent additional 672-case pinned-Torch probe checked the reduction
route model against actual `sum` and `as_strided -> clone -> backward`, with
prefix lengths 1/3, fourteen trailing sizes and extents 17/33/65/257. Its result
supports the reduction model. It is separate from native execution and does
not add 672 native cases to the table above.

The upstream source and its license are retained under `provenance/`, pinned
to PyTorch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
This implementation targets that CPU order. Other processor implementations,
parallel reduction orders, multiple zero-stride axes, arbitrary overlapping
geometry and the rest of the PyTorch contract require their own implementation
and validation. The exact 2803 counterexample remains preserved in history.

## Build and evidence

Run `build.py` under Python `-I -S -B` with `--parent` pointing to the exact
2803 aggregate, the pinned `--compiler` and `--linker-image16`, an ordinary
`--repo-root` containing the original partition/link support, and a fresh
`--output`. The builder runs the source inverse, partitioner and native cold
compiler/linker; it does not grant numerical qualification.

The existing exact sources in `tests/typed_inline_view216_v1` and
`tests/typed_view_zero2794_stress_v1` accept a fresh reference, `--binary` and
fresh output directory. Their actual new-image reports are under
`reports/typed_view_order2803_v1`.

The complete Library archive contains 11492 entries and 10746 files with no
exclusions: the cold source/objects/link inputs, all support input copies,
both full reference reports, every wire stream, complete compressed Owner
snapshots, requests, terminal streams and original supervisors. Its member
bytes, modes and gzip/ZIP CRCs were completely read back. The Git receipt
identifies the exact saved archive and SHA-256.
