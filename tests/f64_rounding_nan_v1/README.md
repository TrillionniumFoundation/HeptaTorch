# Actual legacy F64 rounding and frac regression

This gate exercises native legacy commands `(3, operation, tensor)` for
19 = trunc, 20 = floor, 21 = ceil and 22 = frac. It closes the active F64 trunc
signaling NaN mismatch against the pinned CPU reference while checking the
other users of the inherited scalar helper.

## Fixed reference and inputs

`reference.py` executes actual Torch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 selected before import and
both thread counts set to one. It verifies the fixed official identities of
`torch/__init__.py`, the loaded `_C` extension and `libtorch_cpu.so` before and
after collection. It records every result's geometry and complete physical and
logical bytes. The inherited collector and identity helpers are pinned in
`inputs-lock.json`.

The 92 fixed recipes include:

- 68 scalar words: positive and negative signaling/quiet NaNs with distinct
  payloads, both zeros and infinities, subnormals, finite extremes, and the
  immediate IEEE neighbors of .25, .5, 1, 2, 2**51, 2**52 and 2**53.
- Fifteen vector lengths, including both sides of common vector boundaries.
- Contiguous ranks 2–4 and empty ranks 1–4.
- One 16,384-element input covering every F64 exponent class with both signs
  and four fraction patterns, plus 257 deterministic raw words.

The fixtures contain input bits only. They do not calculate expected rounding
or frac outputs in Python.

```sh
/path/to/pinned-torch-python -I -B tests/f64_rounding_nan_v1/reference.py \
  --output build/f64-rounding-nan-reference
```

## Native execution

```sh
python3 -B tests/f64_rounding_nan_v1/run.py \
  --binary build/extensions2431/native/heptatorch \
  --build-report build/extensions2431/native/build.json \
  --expected-source-sha256 dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d \
  --reference build/f64-rounding-nan-reference \
  --output build/f64-rounding-nan-native
```

The binder checks the complete HIA source, the exact wrapper and historical
body alias, every fresh native object, compiler and linker identities, full
link input, executable bytes and actual build process streams. It reuses the
unchanged complete-build binder from `rankn_rounding_v1`; the supplied source
hash selects the complete image without changing any numerical predicate.

Each case compares all eleven snapshot fields against actual Torch. Complete
Owner observations check the Tensor/Storage/Version population and bytewise
source immutability after every operation. Outputs must remain readable after
releasing the input, and releasing all outputs must reclaim every owner.

The integrated2431 run passed:

| Check | Actual count |
| --- | ---: |
| Fixed recipes | 92 |
| Actual Torch calls / native legacy calls | 368 / 368 |
| Elements compared bit for bit | 68,960 |
| Invalid-handle / late-command rollback controls | 12 |
| Stale-input rollback controls | 92 |
| Native transaction frames | 849 |
| Complete Owner observations | 1,131 |
| Native sessions with clean EOF and exit | 7 |

`qualification.json` records the exact integrated source, ELF, native build
report, actual reference and native gate hashes, together with the earlier
common2019/combined2035 failing observation. Raw frames, complete Owner CAS and
reference observations were retained in the development run directory; they
are not republished as a large archive. This scoped run does not claim an
independent pure replay or a full wheel installation archive.

The 2,036-function source composed directly after combined2035 passed source
admission only. Native acceptance above belongs specifically to the integrated
2,431-function image. No global default changed, and this gate does not certify
the broader PyTorch rewrite as complete.
