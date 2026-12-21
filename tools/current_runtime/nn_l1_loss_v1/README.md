# Bounded F32 L1 loss and same-image regression packet

This packet preserves the complete frozen experiment for `heptatorch.nn.functional.l1_loss` and `heptatorch.nn.L1Loss`, its native three-function layout fix, and the recorded regressions on the same native image. It provides a portable byte-checked restore and pure replay entry. It does not execute Torch, native tensor producers, compilers, or linkers during replay.

The tested explicit L1 APIs passed 410/410 cases. These observations cover the fixed F32 population: ranks 0–4, weighted and unweighted forms, reduction and legacy-reduction behavior, warnings, layouts and aliases, three backward traversals, metadata, Storage/Version identity, ownership, cleanup, and invalid inputs. This is a bounded population, not a full PyTorch implementation or a default-runtime promotion. All 17 full-contract gates remain open.

## Immutable history and qualification

The sole L1 Torch reference is the original frozen 410-case capture in the scientific records. It is never resampled. The original observer and comparison source is executed unchanged.

| Recorded L1 stage | Passed | Cases | Sessions | Frames |
|---|---:|---:|---:|---:|
| Original baseline | 0 | 410 | 410 | 16,865 |
| Native composition | 371 | 410 | 410 | 49,751 |
| Three-function layout correction | 410 | 410 | 410 | 52,561 |

Every original failed case and comparison difference is retained. Finite F32 values, infinities and signed zeros use exact words; NaNs use the original class policy with complete raw diagnostics preserved. Warning, metadata, ownership and exception policies are unchanged.

| Final qualified population | Cases | Sessions | Frames | Frontend |
|---|---:|---:|---:|---|
| L1 F32 | 410 | 410 | 52,561 | Final L1 current12 |
| Weighted F32 MSE | 173 | 173 | 23,218 | Final L1 current12 |
| Unweighted F64 MSE | 93 | 93 | 8,426 | Final L1 current12 |
| Current regressions | 308 | 309 | 38,571 | Final L1 current12 |
| Frozen regressions | 163 | 163 | 15,532 | Separate original frozen11 |
| **Total** | **1,147** | **1,148** | **138,308** | Populations kept distinct |

The 984-case current12 population uses the same final 12 frontend modules. The separate 163-case population keeps its original frozen11 modules. Unweighted F64 MSE retains its earlier bounded 4-ULP policy; this packet does not substitute the later strict weighted-F64 population. The original axis-093 expectation failure (121/122, comparator exit 1) and its explicit corrected policy (122/122) are both replayed. The historical old RNG18 custody gap remains open.

All five history/requalification runs replay 1,496 cases, 1,496 sessions and 150,821 frames. Adding the separate 471-case regression replay executes 1,967 cases, 1,968 sessions and 204,924 recorded frames. Historical failures count as preserved evidence, not new semantic passes.

## Native source and products

The qualified image is 14,417,920 bytes with SHA256
`482da50ac3ef3e6f6be299c9069541edbc5e9678faf31bafdeecf7da40eab7db`.

The runtime is 12,499,664 bytes with SHA256
`7f58ee5eb188f387997f253f14cee1e1d7767902024f624d32b16ad63fe1c9fa`.

Only `opt_in_abs_f32`, `expm1_previous_incoming_describe`, and
`scalar_previous_incoming_mark_preserve_targets` change. The other 3,842 function bodies, all 31 unit placements and all 14 limits stay fixed. There are no new function bodies or Version writes. Complete function, runtime, unit and manifest inverse transformations are retained. External calls decrease from 32,755 to 32,753, leaving 15 slots under the existing limit.

The independent product reader consumes a fixed 229-file closure. It checks the complete 66 products, 32 real cold tool processes, object/image/source relationships, link request, source partitions and stack evidence. The maximum stack path remains 387,056 bytes, with 391,152 required including the 4,096-byte reserve. The original cold-build report remains explicitly cold-only; numerical qualification comes from the separate captures above.

Historical identity evidence has an explicit boundary: 69 controller inputs have original nine-field physical records; all 37 cold-child inputs have exact historical byte/hash records. Their intersection is 32 files. The other five cold-child inputs have no separately recorded historical nine-field identity. The reader records that absence and checks current read stability. Newly restored files receive new physical identities and are never presented as the original inodes.

## Replay

First restore the published predecessor packet `nn_weighted_mse_loss_v1` using its own documented entry. Its scientific manifest must be exactly 32,405,840 bytes with SHA256
`deac0337ea044cd2b5b79ba2cbdf093151f21f28209b9d95c9d28dbbfe34f957`.
Its immutable namespace tree is `dd27901b3d38b88b9cc11c07b7daee8359c0deb2`.

Then run, using absolute paths and a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/nn_l1_loss_v1/run.py \
  --weighted-restored /absolute/weighted-output/restore/restored \
  --weighted-manifest /absolute/weighted-output/restore/manifest.json \
  --output /absolute/new-l1-output
```

The entry checks every public execution input, reconstructs the scientific archive, verifies every archive member and fully restores all logical scientific files. It then runs the original observers and comparers over recorded request/response frames, checks the independent products through the portable reader, and rechecks all restored scientific bytes and identities. Every child request, stdout, stderr and terminal record is retained. Original private operator SDK envelopes are excluded from the public packet.

`transport.json` and `qualification.json` bind the complete scientific selection and the final checker. The scientific manifest maps each original source path to `originals/<absolute-path-without-leading-slash>`, retaining original bytes, mode and historical physical metadata separately from restoration metadata. `source/` and `derivation/` preserve the complete reader predecessors, successors, replacements and inverse proofs.

## Explicit remaining scope

This population validates explicit L1 access. The fixed `nn.py` still omits `L1Loss` from its existing `__all__`; star-import/export behavior is not qualified by these 410 cases. A later independently frozen population must qualify that change. F64 L1, broader dtypes/devices, full PyTorch contracts, source33/original35 promotion and the default runtime remain outside this packet's qualification. The public entry does not claim otherwise.
