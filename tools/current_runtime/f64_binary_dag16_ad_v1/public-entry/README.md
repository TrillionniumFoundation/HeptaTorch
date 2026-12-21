# Complete public-entry custody

The first public verification in the new instance completed in 11.972275516 seconds with exit 0, complete stdout/stderr and zero stderr bytes. `report.json` and `terminal.json` preserve that actual result. The separate older entry interrupted by environment reconnection remains UNKNOWN in the main archive; it is not relabeled by this result.

`index.json` and four canonical base64 XZ parts preserve all 2,532 files and 252,810,282 bytes present in that completed public-entry directory and its controller. The recipe uses exact content and mode references into the complete main archive for unchanged files, plus 42 complete new content objects. It records the original physical identity separately. References do not assign historical inode or timestamp identities to restored copies.

After the main public command has restored the originals, verify every byte of this additional custody capsule with:

```sh
python3 -I -S -B tools/current_runtime/f64_binary_dag16_ad_v1/source/verify_public_entry.py --restored /absolute/public-output/restored --output /absolute/new-proof-result.json
```

This command reads every backing file and new object. It does not execute the native runtime, compiler or Torch. `verification.json` is the actual independent complete-backing check performed before publication. The sealer and verifier sources are included under `source/`.
