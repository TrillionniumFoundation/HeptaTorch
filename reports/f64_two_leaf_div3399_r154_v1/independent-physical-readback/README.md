# Complete independent division48 physical readback

The existing source `41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c` and native image `262adf3c7f3a2e68fd1bc0fa5b9960809470dfd1a2068528c8b8ce9e79ea40d3` passed this independent offline join. The reader did not run the native image, Torch, or the original replay. Its audit hook rejects child-process and network attempts; the actual attempt census is empty.

## Actual scope

The full reader checked all 4,056 original artifact files (135,411,687 bytes), their modes, all 1,071 complete Owner images (696,227,184 decompressed bytes), 48 sessions, 8,769 frames, 24,291 Owner reads and all 1,652 mapping reads. It joined 799,176 complete descriptor words, every live row in all eight object tables, 144 actual reference events, 1,154 physical reference snapshots, and final reclamation of 401 known descriptors.

All 96 individual reports match their complete aggregate rows. Native and raw replay data differ only in the four explicit execution-mode fields; every other typed JSON value is identical. Python preserves the full integer words. Expected floating-point bytes, geometry and Versions come from the complete recorded fixed Torch reference.

The additional control reader uses the entire unchanged original response parser. It joins every rejected response in order: 814 allocated-prefix controls, 393 stale references, 10 Saved-version errors and 2 freed-graph errors. Every complete Owner rollback and every declared mapping rollback is checked against the actual frame bytes. Each Saved/freed request names the physically decoded target and seed.

The whole historical custody join checks all 17,467 private records, 12,567 official-member comparisons and 499 source records in the complete original custody image. It does not rescan or recreate the current private installation.

## Complete outputs and reconstruction

`actual/report.json`, `actual/complete-report-identity.json` and `actual/complete-reference-custody-join.json` are complete direct report files. The five parts under `report-archive/parts/` preserve every byte of all 51 output reports, including all 48 detailed case reports; total output size is 9,767,039 bytes.

From a checkout, restore all output reports into a fresh directory:

```sh
python3 -I -S -B tools/current_runtime/div48_complete_physical_join_r154_v1/restore_report_archive.py --archive reports/f64_two_leaf_div3399_r154_v1/independent-physical-readback/report-archive --output /tmp/heptatorch-div48-complete-proof
```

The decoder checks every published part, complete gzip and tar identity, CRC/EOF, all member names, bytes and modes, and rereads every restored file. Its actual completed restoration is archived alongside the parts.

The preserved original execution config records the exact paths used for the physical run. Its complete input corpus is reconstructible from the original 138-part artifact archive (publication `0f02b1cc3b75302e3b826aa64ca6fd12c07ccfed`, index `d0c2102944b5e342043c62b9a049c42c611f24a2`), complete report transport (publication `b2c1ff82ae007420ecb1d0493626ea8dec5e9ccb`, index `1e5ec2e4e7061b1e7bff12d017d66fb984cb59b0`), and original 43-part custody manifest retained here. Reusing a different local directory requires an explicit path-only execution config and its new full SHA; the historical config is preserved unchanged.

## Source lineage and limits

The source admission actually restores every complete prior module and reproduces each derived module exactly. The Owner decoder class, snapshot implementation, complete custody function, response parser, and unrelated original functions remain unchanged. The event extension admits only the fixed reference's genuine Saved/freed error actions and requires full before/after error-state equality. All prior successful-event checks remain.

The new exact tar is 139,581,440 bytes. The data-only archive bound is explicitly increased from 128 MiB to 192 MiB, with an added exact byte-length condition; all complete gzip/tar/Owner/frame predicates are retained.

This result covers the declared 48 both-gradient division cases on this exact image. It does not qualify single-gradient division, other source images, the full original35 gate, or a complete PyTorch rewrite. Public `is_view` remains checked by the original gate and is not independently inferred by this physical decoder. Interior-frame family invariance remains outside this result.
