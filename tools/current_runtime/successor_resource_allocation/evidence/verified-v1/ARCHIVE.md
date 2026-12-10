# Complete original resource7 evidence archive

All four ordered parts in this directory reconstruct the original 3,332,752-byte execution and source-derivation archive. Its SHA256 is `732c11afaf013c53ef17c880123f3c1ef8916b8c7dd8e7f7ea42d0d05a09c199`; its Git blob SHA1 is `bf7cf7144d48744f8d4b78ec9eb5996759328eb3`.

From the repository root, verify every part and the complete original byte stream:

```bash
python3 -I -S -B tools/current_runtime/logsigmoid_f32/assemble_evidence.py \
  --manifest tools/current_runtime/successor_resource_allocation/evidence/verified-v1/complete-execution-and-source-derivations.tar.xz.parts.json \
  --verify-only
```

To materialize the archive, replace `--verify-only` with `--output /absolute/path/to/a/new/resource7-evidence.tar.xz`. The destination must not already exist. The unchanged published assembler verifies all part lengths, SHA256 values and Git object hashes, then the whole reconstructed archive before publishing a fresh output.

The complete recorded verification stdout and process receipt are included here. The exact published assembler, SHA256 `ca4a4a52f3bf85705c9e55d5230bf171f80ac1e35a48a9aa274cb16ea39718b6`, actually read all four original parts, exited 0 and produced no stderr. Every uploaded part was separately matched to the original Git blob hash.

This is lossless publication of the original resource7 records. It does not claim that newer mixed-resource fixtures have run, transfer the original qualification to another native image, or establish full PyTorch replacement.
