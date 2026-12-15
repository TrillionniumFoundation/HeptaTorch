# Triangular out= and in-place writes: fixed actual reference

The input population was frozen before either the new HIA implementation or its actual Torch reference ran. It contains **6,660 complete raw recipes**: 5,580 bounded same-dtype/same-shape writes and 1,080 separately identified overlap diagnostics. All diagnostics remain in the input population and in the recorded actual outcomes. An implementation refusal is not counted as agreement with a successful Torch operation.

The six dtypes are F32, Bool, Int64, F64, F16 and BF16. The population covers every rank from 2 through 64, both triangular directions, separate Storage, exact aliases, retained views, contiguous/transposed/gapped geometry, 216 empty inputs, signed-64 diagonal extremes and 576 noncanonical Bool cases, including widths 31, 32 and 33. Resize, dtype conversion and autograd are separate remaining contracts.

`observe.py` executes only the actual `torch.tril(..., out=...)`, `torch.triu(..., out=...)`, `Tensor.tril_()` or `Tensor.triu_()` call. It records before and after snapshots of both operands, every actual `_base` link, all physical and logical bytes, original external buffers, implementation and Python identities, Version, literal exceptions and warnings. Both successful calls and exceptions retain their complete after-state. No matrix mask or expected write result is computed in Python.

`reference.py` and `reference_rows.py` recover the complete frozen original reference collector and pure reader by a counted, fully reversible substitution of the operation-specific observation and row checks. All original wheel, immutable-member, process mapping, source-census and fixed execution-profile checks remain unchanged. `reference_custody.py` similarly preserves the original complete private-interpreter and dependency predicates. The reference is the locked Linux x86-64 CPython 3.12, CPU Torch 2.15.0+cpu, AVX2, one-thread profile from the repository lock.

## Execution

```sh
PRIVATE_PYTHON -I -B tests/rankn_triangle_write_v1/reference.py \
  --wheel COMPLETE_ORIGINAL_WHEEL --output EVIDENCE/write-reference
python3 -I -S -B tests/rankn_triangle_write_v1/reference_rows.py \
  --reference EVIDENCE/write-reference --output EVIDENCE/write-reference-read.json
python3 -I -S -B tests/rankn_triangle_write_v1/reference_custody.py \
  --evidence EVIDENCE --output EVIDENCE/qualification.json
```

The custody command also requires the complete private-environment and dependency reports before and after collection, copied-installation manifest and resolved dependency plan. `.github/workflows/hia-triangle-write-reference.yml` creates and verifies that independent environment, runs all recipes and the pure reader, and retains the full original sources, observations and process streams even on failure. A second artifact contains every reference input and bound custody record for complete local differential work.

Population SHA-256: `69f8200e767b15b031165c731d3c3d7d365a7017bf4d838d276e34305cd90994`. The initial publication starts the actual reference job; no native qualification or completed whole-PyTorch rewrite is claimed by these reference sources.
