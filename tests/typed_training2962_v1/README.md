# Same-image F64 regression adapters

The native and original54 runners preserve the complete original test logic in
`tests/f64_unary_input_matmul_v1`. Only the exact source/native identities and
expected function count select this combined runtime. `identity-adaptation.json`
records the whole-file inverse, which was independently checked again before
publication. `cases.json` is the unchanged 44-case population.

Use `--build` with the `native` directory produced by the registered
`typed_training2962` build. The required original transport modules remain in
`tests/f64_clone_input_matmul54_native_v1`. Run with `python3 -I -S -B`; the
actual PyTorch reference is generated separately by the original `reference.py`
using its pinned interpreter and oracle. Reports are under
`reports/typed_training2962_v1`; complete large JSON reports use lossless gzip.
