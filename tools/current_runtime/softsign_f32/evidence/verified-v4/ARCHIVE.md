# Complete Softsign native evidence archive

The 25 numbered parts beside this file reconstruct the original archive byte for byte. They are a transport representation of the previously recorded Softsign execution, not a new native execution or qualification of a different candidate.

- Original archive length: 25,634,736 bytes.
- Original archive SHA256: `96cd7d4d38b392b412ae1ddd1ca2b7f8ae8f4927c634ad84d368d59959ccd9a9`.
- Original Git blob SHA1: `ee0360c2224ca59bd614eb3904da648db9aafd99`.
- Ordered part lengths, SHA256 values and Git blob SHA1 values are recorded in `complete-native-evidence.tar.xz.parts.json`.

From the repository root, verify all parts and the whole reconstructed byte stream:

```bash
python3 -I -S -B tools/current_runtime/logsigmoid_f32/assemble_evidence.py \
  --manifest tools/current_runtime/softsign_f32/evidence/verified-v4/complete-native-evidence.tar.xz.parts.json \
  --verify-only
```

To write the exact archive, replace `--verify-only` with `--output /absolute/path/to/a/new/softsign-native-evidence.tar.xz`. The destination must not already exist. The assembler verifies every ordered part, then the complete archive, before publishing the output.

The recorded verification ran the exact published assembler (SHA256 `ca4a4a52f3bf85705c9e55d5230bf171f80ac1e35a48a9aa274cb16ea39718b6`) against all 25 original parts, exited successfully, and produced no stderr. Its complete stdout and process receipt are preserved here. Every published part blob was independently matched to the recorded Git object hash before this commit.

Use the original source, native reports, reference provenance and physical replay results to assess the bounded Softsign qualification. This transport verification does not transfer those results to the later combined runtime, and does not establish complete PyTorch coverage.
