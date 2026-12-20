# Portable rank5 view-audit entry: fresh cold build and complete evidence

This entry restores the fixed 177-file / 167-unique-input capsule into a new directory, derives the complete parent and current sources through counted whole-source inverses, and runs all 31 native compiler units twice with the original limits. The entry source lock contains 13 files.

```sh
python3 -I -S -B tools/current_runtime/scan3924_portable_entry_v1/run-rank5.py \
  --source-lock-sha256 37b78de934bd9313ef132b0878fb830c8ecbd9f8853cefddeabe09fa0e42fd0b \
  --output /absolute/path/to/a-new-output-directory
```

The optional `--capsule` argument overrides the sibling capsule directory. The output directory must not already exist. Python 3.12 was used for the preserved actual execution. No previous object files or native image supply either cold build.

The actual unified execution completed with exit 0, both stream EOFs, no stderr and no forced cleanup in 299.605980 seconds under the original 1200-second outer bound. Both cold images are 13639680 bytes with SHA-256 `e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603`. The source is 12854503 bytes with SHA-256 `41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398`. All 64 actual tool processes, both sets of 66 products and all 31 units were checked.

The original full 480-case observer and 25 negative controls were newly run against this physical portable build. They passed with 5976 snapshots, 83664 compared fields, 40656 frames, 928 backward calls and 16 expected Saved-version errors. There were zero field differences, missing snapshots, observation failures or replay failures. The fixed reference was restored from its complete archive, without running Torch again.

`evidence-index.json` describes 178 complete source, control and report records totaling 16824042 original bytes. All original bytes and exact integer metadata are preserved in 45 base64 parts. This evidence archive includes the complete joined 480 and 25-control reports. It does not include the per-case raw 480 record population or native object contents; the complete 3451-record 480 archive is a separate deliverable.

Independent recovery verifies every part, complete gzip CRC and EOF, every original content digest and mode, and the actual entry/cold-pair/480/pure25 joins:

```sh
python3 -I -S -B recover.py --package . \
  --index-sha256 0ff87652fe1c4839d31a8be736a316b590c050c5b52c505e9f598624d56dc0ff \
  --output /absolute/path/to/a-new-recovery-directory
```

The preserved independent recovery passed for all 178 records. It executes no producer and transfers no earlier physical identity or numerical qualification. These results cover this finite suite and the true rank5-view paths it exercises. Tensor21, public cumprod90, Saved84 and reshape36 are separate pending regressions. The newly identified direct dense rank5 F64 cumsum path is outside this qualification. Full PyTorch rewrite completion, production qualification and the original35 gate remain false.
