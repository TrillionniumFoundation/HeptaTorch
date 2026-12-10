# Complete cold-build archives

The complete v3 and v4 cold-build archives are stored in ordered binary parts.
The GitHub connector limits an individual MCP request, including base64, to
16 MiB. The split preserves every original compressed byte. Each adjacent
`complete-two-cold.tar.xz.parts.json` binds every part and the complete original
archive with both SHA-256 and its Git blob identity. The existing publication
manifests and all original reports remain unchanged.

Verify the complete stored archive without writing another copy:

```sh
python3 -I -S -B tools/current_runtime/logsigmoid_f32/assemble_evidence.py \
  --manifest tools/current_runtime/logsigmoid_f32/evidence/complete-two-cold-v4/complete-two-cold.tar.xz.parts.json \
  --verify-only
```

Replace `--verify-only` with `--output /absolute/fresh/complete-two-cold.tar.xz`
to materialize the exact original archive. The streaming assembler verifies
each complete part and the final archive before publishing the fresh output.
The archive's per-member byte, mode and census records are retained in its
original publication manifest.

These two complete native build runs occurred before the physical workspace
migration. They retain their real original inputs, process receipts and paths.
Fresh compilation and strict numerical qualification in the relocated
workspace have separate records. Reassembling an archive grants no new runtime
qualification.
