# Restore all original2829 validation inputs on a hosted runner

`restore.py` reads the seven exact artifacts from completed run `50050148245`, attempt 1, commit `1fb8093ccf937ae8b0e5d2c67412ec68330da24b`. The original tree is commit `a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a`, validation tree `1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544`. The complete population is 2,829 files and 708,963,896 original bytes.

The six original XZ parts total 538,708,368 bytes with SHA-256 `bfd7381467b62cbd4d3f437c3a1bcb5e0727ce9ffb3a0b912af2538a9ebf743d`. Every outer ZIP, complete member, ordered byte range, original directory mode, Git blob and compressed EOF is checked. The unchanged original `validation_inputs.py` reconstructs the Git tree and reads every restored file. Historical reports are retained as bytes and give no numerical qualification.

The transport downloads one part at a time. After reading that whole ZIP and part successfully it retires only its own new download cache; the complete source bytes remain in the restored tree and in the fixed original GitHub artifacts and Library versions named in `inputs.json`. A supplied local ZIP is never deleted. Authentication is removed on cross-origin redirects using the same pinned source already used by the F64 artifact downloader. A signed redirect or token is never written to a report.

```sh
python -I -S -B tools/ci/validation2829_artifacts_v1/controls.py --output /new/transport-controls
python -I -S -B tools/ci/validation2829_artifacts_v1/restore.py --repository /absolute/driver --output /new/full-validation
```

For the network invocation supply `HEPTATORCH_ARTIFACT_TOKEN` only to this process. The repository must contain the unchanged `tools/ci/f64_original2831_v1/download_original.py` specified in `inputs.json`. The resulting source is `/new/full-validation/validation-source`; pass that to the complete `tools/ci/full35_image16_v1/materialize.py` preparer. All input preparation and both capture domains must be frozen before the joint original33, original F64 and original35 execution.

For a local whole-byte replay, supply `--local-fixed-zips /absolute/original-zips` containing `summary.zip` and `part-01.zip` through `part-06.zip`. All exact fixed original byte identities still apply.

## Actual verification scope

The 26 small explicit transport controls passed: three complete positive fixtures and 23 refusals. These cover all six parts, private cache ownership, read-only supplied originals, exact file and directory modes, missing/duplicate/extra entries, byte corruption, wrong modes, symlink members and source paths, absolute/parent paths, part order and overlap, bool-as-index, part/whole hashes, inconsistent indices, trailing or truncated ZIPs, and refusal to retire a file outside the owned cache.

The full immutable 2829 tree was separately restored and accepted by its original reader in the integration work. This new hosted downloader has not yet downloaded the complete seven artifacts in a hosted execution. Its small controls add no HIA, Torch, Owner, F64 or original35 numerical qualification. The full hosted invocation is part of the upcoming joint pipeline.
