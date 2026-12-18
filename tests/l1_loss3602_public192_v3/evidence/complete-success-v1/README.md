# Complete successful L1 public192 observations

This archive preserves all 1,588 files from the successful native observer, the original pure replay output, and eight complete paired-build reports/product maps. Its 990 content objects contain 8,658,537 logical bytes. The complete index records every original path, byte count, SHA256, mode and observed filesystem identity, including integer timestamps without rounding.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| complete.tar.gz | 802546 | 7cc5fe244d64ac7295048119341728d6929b050775f0c51e28459d4cfb35f8fb |
| Uncompressed TAR | 8919040 | 3e86f718b6341ed739e150a31bb425a7af74746968730d73eb46bf0032c2fc66 |
| Complete index.json inside TAR | 681777 | f392cae776fe859587d6929754b778c143e1ef93eee8b3f001ef41e883848dae |
| Original actual pure comparison | 283671 | 377348ba87ba4d87b30ff11e713d8e29f7e3d13ed58e98b00bc9601947988473 |

The source is 3,602 HIA functions, SHA256 7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00. The actually observed native image is SHA256 a5689d0de599d205497080c032c0493129971f77a54b8996ef6b13e1350187c6. The archive is data; it does not execute the image or Torch.

## Independent recovery and replay

The integrating agent restored every file in this archive plus all 28 original fixed-reference files, verified all full byte counts, hashes and modes, and executed the exact original 14,817-byte comparer. It reread all 1,381 comparison inputs, replayed all 6,624 original frames and reconstructed every native case row byte for byte. The 192 cases, 288 backward cycles, 1,680 snapshots and 20,160 fields passed again: 6,142 F32 words exact, four under the original finite tolerance and zero differences. NaN, signed-zero and infinity policies remain exact.

The only normalization used to compare the new report with the historical report is the explicit map of input filename keys from the recovery directory to the original H directories. After that path-only map, the entire report is byte-identical to the original actual comparison. All values and all other report fields are compared unchanged. Both raw reports and the full path map are retained.

From a checkout, run with a fresh output directory:

```sh
python3 -I -S -B tests/l1_loss3602_public192_v3/evidence/complete-success-v1/recover_and_replay.py \\
  --archive tests/l1_loss3602_public192_v3/evidence/complete-success-v1/complete.tar.gz \\
  --reference-archive tests/l1_loss3599_public192_v2/evidence/complete-reference-v1/complete.tar.gz \\
  --comparer tests/l1_loss3602_public192_v3/evidence/preparation/compare.py \\
  --output /absolute/path/to/fresh-l1-recovery
```

The original failed predecessor remains under `../strict-v2-failure/` with its own image and 32 differences. No result is transferred to the combined runtime or to untested dtypes or subsystems.
