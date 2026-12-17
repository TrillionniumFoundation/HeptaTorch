# Original Generator ABI cases with workspace32 tools

This runner executes the original 59 Generator ABI cases against the fixed common2711 native build and a separately cold-built workspace32 toolchain. It changes only the two original linker identity constants; all original test functions, assertions, client bytes and HIA probe bytes are checked unchanged.

```bash
python3 -I -S -B tests/generator_abi_workspace32_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --build /absolute/path/to/common2711-build/native \
  --stack-build /absolute/path/to/workspace32-build \
  --output /absolute/path/to/new-abi59-output
```

The build directory must contain the complete original 52 units and objects, runtime source, native executable, manifest, toolchain and build receipt. The toolchain directory must contain its actual `native/` products. A missing or mismatched input is rejected before the output directory is created. Existing output directories are rejected.

The successful result is `PASS_ORIGINAL59_COMMON2711_WORKSPACE32`. This establishes the original 59-case ABI population for the specified image and tools. It does not establish all Generator131 cases, the original35 suite or full PyTorch compatibility.

The observed local run and its offline evidence limitation are recorded in `reports/generator_abi_workspace32_v1/execution-observation.json`. The separately published cold-pair reader at `tests/generator_workspace32_abi59_ci_v1/pair.py` has different source and requires its own execution; the local pair result is not transferred to it.
