# Ordinary F32 activation APIs: one qualified native image

This package combines the native and client changes for out-of-place Hardtanh, ReLU6, LeakyReLU and Threshold. It includes the complete 82-file HIA source tree, the current 14-file Python client, pinned compiler and linker executables, and complete source/client inverses for the common image and both implementation donors.

The qualified Linux x86-64 image is 16,670,720 bytes, SHA-256 `cb9afb18bc92efe594bcf6ebf4d49bfbeadf4ab9b68cb5e98b30356b35aabd37`. It has 4,328 functions and 64 compilation units. All original 14 limits, existing function owners, ABIs, imports and exports are preserved. Image headroom is 106,496 bytes.

## Actual results on this image

| Frozen cohort | Passed | Ownership | Fresh wire replay |
| --- | ---: | ---: | ---: |
| Hardtanh / ReLU6 | 252 / 252 | 252 / 252 | 252 / 252 |
| LeakyReLU / Threshold | 324 / 324 | 324 / 324 | 324 / 324 |
| Original Saved-error messages | 42 / 42 | Original message control | 42 / 42 |

The two API cohorts compare exact F32 payload bits, shape/stride/offset, versions, public identities, error classes and their original API semantics. They retain all original eight-table ownership checks and full native replay. The separate 42-case cohort checks the original exact error messages and replay. Its bounded original F64 cases are preserved; it does not include the stopped high-rank work.

Earlier failed comparisons remain in the restored evidence tree: Hardtanh 0, 190, 248 and 252 of 252; LeakyReLU/Threshold 0, 320, 318 and 324 of 324. No prior 384- or 494-case qualification is transferred to this image. These are bounded qualifications, not completion of the PyTorch rewrite or universal API support.

## Restore and inspect

Use fresh output directories:

```sh
python3 restore.py --output restored
python3 restored/source/RECONSTRUCT.py restored/source inverse-check
```

The second command independently reconstructs all 82 source files and 14 client files for each of `common`, `hard` and `root`. Complete function and client diffs are also visible in `changes/`.

## Rebuild

```sh
python3 run_qualification.py --root restored --output rebuilt --mode build
```

The bundled toolchain performs the original 64 compilations and link. The runner requires the exact qualified image hash, not merely a successful exit. It downloads nothing.

## Re-run the frozen API controls

```sh
python3 run_qualification.py --root restored --output hard-check --mode hard252 --native rebuilt/cold/heptatorch
python3 run_qualification.py --root restored --output piecewise-check --mode leaky-threshold324 --native rebuilt/cold/heptatorch
```

These two runs use the frozen reference observations and do not require Torch. They require Linux and permission for the worker to read its own native child's complete ownership state.

For `--mode messages42` or `--mode all`, also supply `--torch-python` and `--torch-source` for the exact original oracle and its pinned `torch/optim/sgd.py`. The original message runner verifies the oracle binding. No replacement oracle is selected automatically.

## Public evidence projection

The original test cases, comparison rules, reference semantic fields and numbers are unchanged. The two portable plans rebind only five declared path fields for the worker, comparer, ownership observer and its two helper references to relative package paths; workers, comparers and ownership helpers retain their complete original bytes. Reference and actual diagnostic text is projected only where it contains a private local path or network literal. `PROJECTION.json` records every changed string's original and published digest. `EVIDENCE.public.json` records original full-file pins and new public pins separately.

All source and client bytes, including the three complete inverses, are preserved. Full original private diagnostics, ownership captures, process authority records and failed stages remain bound by the internal handoff. Public executable scripts contain no private absolute paths.
