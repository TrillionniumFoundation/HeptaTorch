# Formal Primary v3 full480 and pure25 actual PASS

The exact `e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603` image was admitted through six complete actual source/build reports from two full cold 31-module builds. All 64 tool executions and both sets of 66 products were checked, with the original 14 limits and 1200-second phase budget. The v3 source changes only `to_view_audit` over the preceding v2 source; the complete v2 layout proof and its original parent source gate are still validated.

The unchanged 19-file full480 observer and 7-file pure verifier produced actual PASS: 480 cases, 5976 snapshots, 83664 exact fields, 40656 public frames, 928 successful backward calls and 16 expected Saved version errors. There are zero observation failures, field differences, missing snapshots, replay failures or semantic mismatches. All 25 negative controls rejected their intended corruptions. Native and pure phases naturally exited 0, with both stream EOFs, no stderr, no forced cleanup and no remaining descendants. The fixed reference was not resampled and Torch was not imported.

`archive/transport-index.json` pins all 134 complete transport parts. Their archive contains 3445 original files (74804643 bytes), including all seven records for every case, all full combined reports, all six formal paired/source reports, the exact executed native image, the fixed reference, closed source packages and actual process receipts/streams. The 2416 unique contents are completely indexed; no raw report was truncated or reserialized. The gzip CRC/EOF and every member were verified before publication.

`recovery-source/recover.py` restores and independently verifies every original, including all 40656 complete frame ledgers. Run it using an isolated Python interpreter:

```sh
python3 -I -S -B recovery-source/recover.py --bundle archive --output /tmp/scan3924-rank5-full480-recovered
```

The independent recovery was actually executed and passed; its complete receipt is in `actual/independent-recovery.json`. This historical record recovery does not execute a producer or transfer historical physical identities. The formal run belongs to `PRIMARY_CURRENT_PAIRED_IMAGE`; the historical desktop 9e83 job remains UNKNOWN. A portable new-host entry is a separate continuing work item. Production-wide qualification, original35 qualification and the full PyTorch rewrite are not claimed by this package.
