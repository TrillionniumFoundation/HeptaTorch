# SGD and low-rank owned-gradient implementation

This increment publishes the complete qualified source entry in [public/README.md](public/README.md) and all 20 public-run qualification reports. The source entry restores the exact 60-file HIA implementation, the separate final 14-module client and the committed toolchain, then performs a fresh native build and executes the bounded test suites.

The HIA implementation adds exact F64 SGD dispatch, preserves the gradient-mode operation, restores low-rank self-multiplication to the general operator path, admits the verified F64 view geometry for public inspection, reports supported SumBackward0 identities, and transfers retained implicit gradient views to private ownership. Eleven existing whole functions change and five functions are added. Complete reversible source transformations are included.

## Verified native execution

The 15,093,760-byte image has SHA-256 `07060e1ea1787c7f68e0f03b2345c1a35be6f06c0c6343de95b93d297c7bea34`. It contains 3,974 functions in 42 units, with 32,449 external calls. The public cold build executes 43 native processes and reproduces all 42 objects and the complete products with all 14 limits unchanged.

| Suite | Actual result |
| --- | --- |
| Original F64 SGD | 82 / 82; 11,287 frames |
| Original scalar64 protocol | 25 / 25 |
| No-grad and binary grad_fn matrices | 156 / 156 and 64 / 64 |
| Low-rank gradient and held-alias cases | 48 / 48 |
| Independent native replay | 48 fresh processes; 4,000 frames; 196 whole owner snapshots |
| Original mixed comparison | 46 / 52, including all six SGD cases |

The mixed comparison retains six partition failures: F32 size/section splits, F64 size/section splits, F64 decreasing split indices and F64 transposed chunk gradient-version observations. Its complete comparisons are in `qualification/ORIGINAL52.json`.

Run the public entry from the repository root:

```bash
python3.12 -I -S -B tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/run.py \
  --repository "$PWD" \
  --output /absolute/new/sgd-lowrank-qualification
```

The source entry and its strict 145-member manifest are unchanged from the successful public execution. The complete historical evidence archive has been reconstructed and verified at its pinned operator location. Its remaining Git objects are being added to this same scope; the included `qualification/EVIDENCE_RESTORE.json` records that separate archive check.

The next qualification target is a composed native image containing the F32 partition/refresh, CopyBackward and F64 partition increments. Default-runtime promotion, original full35 qualification and full PyTorch parity remain open.
