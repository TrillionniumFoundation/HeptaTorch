# Complete canonical1009 source and two-cold-build evidence

This directory publishes the entire original source/build evidence archive, including both actual ELF images, rather than only a list of hashes. It contains 675 ordered members: 659 complete files and 16 directories. The decoded tar is 97,372,160 bytes; its regular-file contents total 96,175,805 bytes.

The preserved input roots are `task/canonical1009-two-cold-v1`, `task/canonical1009-two-cold-readback-v1`, `task/restored-source-inputs`, and the original source-seal/build/readback process records under `task/core-publication-v1/processes`. The original manifest has no missing inputs.

## Artifacts and identities

| Artifact | Complete bytes | SHA256 |
| --- | ---: | --- |
| `complete1009-source-and-two-cold.tar.xz` | 4,062,664 | `7a735d1161f9b603f5d7d0024c638e9579139314b951315cc778b06816b6c24c` |
| Decoded original tar | 97,372,160 | `a5a93e2b871272002ce5c87a4c317ba3f03b282ae89c51950b586d551b752162` |
| `manifest.json.xz` | 26,520 | `b8cea78f75f646daa253f2ca65de21f48d76ac3c77ed9fd7dcbb06e3621095da` |
| Decoded full original manifest | 233,391 | `12bc4b3c9c5566bb78bb1f0850e5d6c2bcef5828d298138f7940217669fbd2cf` |

The source is `5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7`; both complete native executables are `5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added`. The original builds each compile all 21 units and link once, with 44 actual compiler/linker processes across independent cold output directories.

## Portable physical verification

From the repository root, run:

```sh
python3 -I -S -B tools/current_runtime/canonical1009_activations/verify_evidence_archive.py \
  --archive tools/current_runtime/canonical1009_activations/evidence/complete1009/complete1009-source-and-two-cold.tar.xz \
  --manifest tools/current_runtime/canonical1009_activations/evidence/complete1009/manifest.json.xz \
  --expected-reader-sha256 031332fc927258f88c3fd6939a6ff8dd51cd29cbe773abf4fbc14c3e29b98e65
```

The reader requires Python's standard library only. It verifies each complete compressed file, exactly one SHA256-checked XZ stream, the entire original tar and manifest, every ordered member's path/type/mode/owner/nanosecond timestamp, and every regular-file byte. It also checks the complete candidate aggregate, both runtime sources, and both ELF images against their fixed identities, then rereads both compressed artifacts unchanged. It does not extract or execute the archive.

The actual reader job `1a25af7afb2-e37d-231a4` exited 0 with durable complete stdout and stderr; its original terminal record, exact request, full streams and full report are included. Both compressed blobs were uploaded with their independently computed Git object identities: `17cb3425cbf52c5be84655ec5bd55d68e617d5e8` and `17537c59e3b3fa88175432915ef1421f2b277517`.

This checkpoint proves complete transport and physical readback of the retained source/two-cold-build evidence. The portable verification executes neither the native runtime nor Torch. Numerical qualifications belong to their separately frozen matrices and receipts; this archive does not transfer those results or mark any full PyTorch rewrite contract complete.
