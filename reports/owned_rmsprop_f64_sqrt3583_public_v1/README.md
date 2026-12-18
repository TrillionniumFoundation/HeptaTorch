# Complete RMSprop F64 public63 evidence

This bundle preserves the complete failed 3582 experiment and corrected 3583 experiment. It contains all 196 staged source, build, custody, durable-job and portable-observation files in a lossless, independently checked container. The six direct producer-source files are convenient review copies; the complete packages and their full manifests are inside the container.

The corrected 3583 image passed 63 cases, 314 cycles, 3,660 snapshots, 40,260 metadata fields, 5,908 F32 words, 5,390 F64 words, and 16,119 public protocol frames with zero differences. Its source is 11,554,242 bytes / a34325a1a11606729e5eb0dbccd3133a1ac95635ea99d8b5daaac30912995b9e, and its paired native image is 13,058,048 bytes / e5945e5e4e1bf2214a2d5bdabb7980dd584611577b1ada807f180476f15944e0. Both full builds produced the same 100 products and modes across 31 compilation units; the original resource gate recorded 40 samples.

The previous 3582 experiment is retained with its original two exact differences. These are two observations of one momentum-buffer value differing by one ULP. No case, expected value, tolerance, metadata field, or raw response check was changed to obtain the corrected result. Both experiments retain zero differences in all 31 previously qualified public cases. Both use the same complete fixed PyTorch reference job 1a289979825-774e-59d2, version 2.15.0+cpu / build d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; the separate inventory commit is 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457.

## Recover and independently replay

Run from an environment with Python and a fresh output directory:

```sh
python3 -I -S -B tests/owned_rmsprop_f64_sqrt3583_public_v1/recover_evidence.py --bundle reports/owned_rmsprop_f64_sqrt3583_public_v1/complete-bundle --output /fresh/rmsprop-public63-recovery
```

The recovery program checks all 50 ordered transfer parts, the complete gzip payload, every one of the 196 original file SHA256 and Git blob identities, the complete original 2,064,117-byte observation ZIP, and all 1,104 archived observations. It restores the original repository paths under `repository/` and every public transcript under `observations/`. It then imports the two original frozen comparators and replays all 32,238 saved response frames, reproducing the old two differences and the corrected zero differences exactly. It runs neither Torch nor a native image.

This recovery and both saved-data replays were actually executed successfully in job 1a289c341d4-774e-5b26, with exit 0, 2,314 stdout bytes, zero stderr bytes and complete streams. Its report and complete durable receipts are included. The original collector job 1a289b615de-774e-5abb likewise completed with exit 0 and complete streams. The original nine experiment jobs, including the failed comparison's exit 1, and the formally fenced historical-unknown launch 1a2899e9c16-774e-5a04 are preserved inside the 196-file package.

## Scope

The exact qualification covers this normal finite CPU F32/F64 RMSprop public matrix: parameter groups; centered, momentum, weight decay and maximize options; None and defined-zero gradients; independent F32/F64 lazy scalar-step creation; stable existing state dtype; public state and Tensor metadata; and normal release. Observed tensors are contiguous and ranks 0–2. All original 26 mathematical cases remain unchanged; 25 original cases are F32 public-compatible, and the additional scalar-step and F64-parameter cases are identified separately.

The ambient dtype mechanism remains consumed only by RMSprop lazy scalar-step creation. This is not complete torch.set_default_dtype coverage, not qualification of every source-supported rank or layout, and not a complete PyTorch rewrite. The separate combined 3595 image requires and has its own independently bound experiment; it is outside this 3583 evidence bundle.

## File manifests

- `bundle-manifest.json` identifies every outer publication file.
- `complete-bundle/transport-manifest.json` identifies the ordered transfer and complete decoded payload.
- `complete-bundle/underlying-files-manifest.json` lists all 196 original files and their full SHA256 and Git blob identities.
- The restored portable-observation manifest identifies all 1,104 complete saved files.
- Large native binaries, complete aggregate sources and full installation-custody files remain retained at the recorded host paths with their complete identities. Both full custody files were read and required equal by the original strict join and appear in the retained-artifact inventory.
