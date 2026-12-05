# Native source lookup verification

The F64 strided projector previously searched the complete aggregate with a
new anchored regular expression for each function name. Whole-source review
repeated that scan for both sides of every unchanged-function comparison.
The new lookup indexes declaration offsets once per immutable source byte
string, preserves duplicate declarations for rejection, and retains the exact
original function-end lookup. The cache holds at most four source indexes.

The original regex implementation and the new implementation produced identical
bytes for every function in the actual 854-function and fixed 858-function
aggregates: 1,712 independent lookups. Five malformed/missing/duplicate cases
also produced the same success or `ValueError` result. Three executable tests
cover declaration order, malformed input, stale-cache prevention, and the
cache bound.

The timed source lookup changed from 72.29 to 0.112 seconds on the 854-function
aggregate, and from 71.07 to 0.125 seconds on the 858-function aggregate in this
run. These are local source-review measurements. The complete fixed858 plus
pre-F64 projection then ran in 34.36 seconds with all original function,
dependency, inventory, and inverse checks. Both complete output sources were
byte-identical to the prior unmodified execution. The fixed858 source remains
`6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd`.

`verification.json` binds the actual reports, raw projection streams, and unit
test output. `pin-updates.json` records current tool hash updates and a separate
current reviewer annotation. The original historical reviewer hash remains in
`COMMON_CONTROLS.md`, and historical execution archives remain unchanged. This
verification concerns source lookup and projection; it does not assert new
native numerical behavior or full PyTorch acceptance.

Reproduce the focused tests from the repository root:

```sh
python3 -I -S -B tests/test_f64_function_index.py
```

The standard `unified_autograd/prepare.py --profile fixed` entry uses the
indexed review automatically and retains its existing exact source and native
image checks.
