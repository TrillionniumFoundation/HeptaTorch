# F64 no_grad and binary grad_fn — R43

This source component changes three native HIA functions on the exact paired-F64 b5e1 baseline. It retains 3969 functions, 42 units, all original owner positions and all 14 resource limits. The image is `3660583e716bf078825953a2e2f0ac8547ea545b9ece6ee14424d37fa2919c4b` (15,073,280 bytes). All 14 public Python transport modules are included; tensor numerical operations execute in HIA.

## Implemented behavior

- F64 add/sub/mul/div honor gradient mode before creating history, including broadcasting and rank 0–4 views. no_grad results are untracked leaves; input history, metadata and versions are unchanged.
- Untracked F64 backward uses the existing no-edge RuntimeError/status 12 path, retaining explicit seed lookup and shape validation.
- Native F32/F64 binary grad_fn inspection exposes AddBackward0, SubBackward0, MulBackward0 and DivBackward0 with retained birth/epoch/clock identity. The transport adds classes 13 and 14. Class 12 is reserved for the separately developed CopyBackward component.

## Actual results

| Qualification | Result |
| --- | --- |
| F64 no_grad matrix | **156/156 strict PASS** |
| F32/F64 binary grad_fn and gradients | **64/64 strict PASS** |
| Original public comparison | **42/52 PASS, 10 failures preserved** |
| Native build | **42 compilations + 1 link, all real exit 0** |
| Independent portable cold build | **all 42 objects and final image identical** |
| Public test entry on the new cold image | **156/156 + 64/64 strict PASS** |

The matrix covers nine layouts, four operations, four requires_grad combinations and computed/shared parents. Comparisons include exact logical bytes, shape, stride, dtype, versions, leaf status, nested gradient mode, explicit factory exceptions, source metadata/gradients and no-edge errors. Node tests include names, immutability and retained identity across inspection and backward. Torch executes in separate processes.

The original ten failures are six partition gradient-version cases and four F64/mixed optimizer dispatch cases. They remain open in this component. The default runtime is not promoted and this is not full PyTorch coverage.

## Reproduce

Reconstruct the exact 60-file candidate using [paired_f64_entry_r43_v1](../paired_f64_entry_r43_v1/README.md), introduced in `8727ae23d5e7ac584072f49a41ac8fb7c0661eb3`. Supply the exact compiler/linker identified in `EXPECTED.json`.

```sh
python3 -I -B -S tools/current_runtime/f64_nograd_binary_gradfn_r43_v1/build.py \
  --parent /absolute/path/to/paired/candidate \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new/build \
  --inputs-sha256 ba6ef9f6dd01de646f5f682aa0b9df83697af76010a72dbc39b8693937b79390
```

The output includes `source/candidate`, `source/client/heptatorch`, `native/heptatorch`, all native objects and `REPORT.json`. The applier checks the exact inverse of every full source file. The builder performs a cold build with no object reuse. Actual relocations are 32,404 of 32,768.

```sh
python3 -I -B -S tools/current_runtime/f64_nograd_binary_gradfn_r43_v1/tests/compare.py \
  --suite matrix156 \
  --build /absolute/path/to/new/build \
  --native-python /absolute/path/to/native/python3.12 \
  --torch-python /absolute/path/to/torch/python3 \
  --output /absolute/path/to/new/matrix-result \
  --test-inputs-sha256 8563b531f053c8d2f2b677ce7627f6f8fcffae973f68231d4df4e093d2c0cefa
```

Repeat with `gradfn64` and a fresh output. `original52` retains every original expectation and returns nonzero while its ten failures remain. Actual oracle and interpreter versions are in the full backend reports.

## Evidence

Final comparison reports, complete cold/source reports, process authority, source derivations and all frozen workers/plans are included. `evidence/packed/INDEX.json` pins 13 complete files, including all native/Torch reports, the full function census and portable build. Decode the ordered base64 chunks, verify the gzip/tar hashes, then verify each extracted member against the index. Raw per-command wire/owner archives remain at the operator paths in these reports; they are not embedded here.

Earlier failures are preserved: the first 156-case matrix exposed no-edge errors and missing native grad_fn inspection; an initial worker syntax error and an access-time-sensitive portable launcher both stopped before cases. Their corrections change neither native expectations nor numeric checks. All nine stable physical fields, including nanosecond mtime/ctime, remain checked.
