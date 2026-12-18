# Complete original33 v2 result archive

The original a38 / 3397 source-admission execution remains **31 PASS, 2 FAIL, exit 1**. Its two failures are `actual-resource-domain` and `coordinator-resource7-actual-and-historical-source-paths`, both recorded against the old complete `typed_descriptor` body pin. The later typed-descriptor source repair has separate evidence. This archive preserves every original result byte and does not reclassify either failure.

All 71 immutable base64 parts were written to Git and read back in full. Commit `d695a352c4e14fd33f7d72d36624fd3b0d3b5d31` contains the complete frozen reader and inputs before execution. The independent reader then actually exited **0**, with 291 stdout bytes and empty stderr. Its local Git freeze `6f6362fea6c56683b768933e7aa8d2646c20c956` contains 78 complete files, each compared with its Git bytes before execution.

The verified archive contains all 30 original compressed reports, all corresponding 30 raw-output identities, and all four original terminal files. It includes the entire 101,033,205-byte FE result. The reader verifies each original binary chunk, each complete Git blob, the combined gzip, the decompressed package, every original report, the original stage order, and the actual original P terminal and stream identities. It streams large decompressed results through SHA256 and retains their exact byte identities.

| Object | Bytes | SHA256 |
| --- | ---: | --- |
| Complete gzip | 4,610,303 | `7ac7c6858303c79bb9230211f8a151e317f8c8b6098f270b5cf6343adefed983` |
| Complete JSON package | 6,472,425 | `ae281a930a7931b168efcfeeb552e74d5bdc94c5a317d7c978ca4b9b87f3e85c` |
| Independent complete readback | 58,257 | `ad723b2cdd1ede885edd01eee32b70275961839366a961672984fde3989fe08f` |

`index.json` is the complete archive index. `producer-index.json` preserves the original archiver's complete census. `recovery-index.json` binds every part to its original immutable H file version and Git object. `readback/complete-readback.json`, `actual-tool-receipt.json`, `actual.stdout`, `actual.stderr`, and `freeze.json` contain the independent verification result and execution evidence.

To reproduce the verification, copy `parts/`, `verify.py`, `request.json`, `recovery-index.json`, `producer-index.json`, and `execution-report.json` into a new directory and run `python3 -I -S -B verify.py` there. The reader creates a new `readback/` directory exclusively, so keep the published results separate from the new run.

No source observer, tensor native program, Torch reference, or numerical suite was re-executed while archiving or verifying these results. Original35 qualification and whole-PyTorch completion remain false.
