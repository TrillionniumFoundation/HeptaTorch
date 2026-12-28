# Complete actual CI21 source-stage records

GitHub run [52217938437](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52217938437) at commit `3700e44d5062b1874e9a96708b932932925014c3` completed successfully. The single job `161476845375` ran all 21 original source stages, including the unchanged original 18 stages and the portable half compose/release stages. Their declared budgets sum to 4,080 seconds; the workflow job limit remains 72 minutes.

The independent artifact reader fully checked the 332,465,385-byte GitHub ZIP (`sha256:21d38142e88b7767e18cc5e9fb6d97fe4d8c34f301779c838d569b46c300e3a0`). It read all 3,916 indexed members totaling 1,292,805,444 bytes, every original command, request, launch, observed resource record, receipt and complete output stream. It also checked six history indexes and 660 history file occurrences, 16 history negative controls, four complete 110-file inverses and 11 portable packed proofs. The final 110 source/client files match the frozen `0aac865e408dde80301878c9be97fefab128288d3b78c9fc2514208161855d3b` source endpoint. The CI-local index has different physical paths and identity `53142de0dca6d53a29be7fc00f4f4d47997e9e909f2d4f36ace5540ba1480fcf`.

The first independent reader stopped with a KeyError because the compose inverse uses separate `complete82_forward_inverse` and `complete28_forward_inverse` flags, while the release inverse uses `whole_forward_inverse`. Both original reader code and its complete failed terminal output are retained. Version 2 checks each exact schema and its flags, keeps all original member/receipt/110-file checks, and passed in 10.756121798 seconds. The complete 31-edit CI18-to-CI21 adaptation and the one-edit format correction are retained in both directions.

## Portable record restoration

```sh
python3 -I -S -B validation/r47-ci21-actual-success-v1/RESTORE.py --output /absolute/fresh-ci21-records
```

This verifies complete package membership and the manifest, decodes all 14 original archive parts, checks every byte of all 178 selected original records, and restores them under a fresh output directory. The archive is 597,503 compressed bytes and 4,836,143 decoded bytes, preserving 4,561,414 bytes of original record contents. Original JSON text, including nanosecond integers, is retained verbatim. The restorer's eight exact identity/count edits from the previously published CI18 restorer are included in `COMPLETE_RESTORE_INVERSE.json`.

The 332 MB ZIP and its full source/object payloads remain on the operator host and in the original GitHub artifact; they are not copied into this compact record package. Restoring the 178 records does not rerun the full artifact reader. `reader/v2/REQUEST.json` and the reader code retain the exact full-artifact invocation inputs, including the two frozen source indexes. Their historical paths must be explicitly rebound for a new independent artifact read.

These are source-stage and artifact-integrity results. The workflow and this archive do not establish new compiler, native numeric, whole-PyTorch compatibility or production qualification. Native196 and other native execution records have separate source/client bindings.
