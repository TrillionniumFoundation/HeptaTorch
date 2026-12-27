# Original 318 follow-up: complete records of the 8e130 failure

Both client roles actually exited 1 on native `8e130adf6a803ce514b9eaaf877ad19195cdee6ce100ca6fd10f5ef3d33b37ee` (16,756,736 bytes), built from source index `0d7b2fdbc62fa13893b07bce6532a82c2c89261f545cc40e9693d0a176d98eb6`. Each role completed four of the original 318 cases: three matched and case 397 had 12 strict field differences. Case 400 reached its third backward checkpoint, then low-rank release opcode 41, handle 21491613699, returned status 9. Neither run completed its first 128-case batch or its replay. These are preserved failures, not a 318 pass.

The original 1,200-second / 4 GiB limits, batch size 128, 30-second native requests, 10-second replay requests, original population and comparison functions remained unchanged. The actual outer durations were 34.120392429002095 and 34.870096369006205 seconds; both outer stderr streams were empty and neither run timed out.

## Complete record coverage

The lossless archive reconstructs 255 exact paths totaling 10,034,299 bytes, deduplicated into 198 contents totaling 9,435,644 bytes. It includes both full native reports, all 206 native artifacts, all 34 original operator files, the exact control bindings and request inverses, four fixed reference observations, and the complete last-wire diagnostics. All four request/response containers are present: 5,265 canonical frames and 7,830 matching frames. All 80 Owner XZ files and their 34,950,400 decoded bytes are retained with the complete census tables and checkpoints.

The full 93,185,648-byte upstream reference and other watched source/tool inputs are retained at their original identities and are not duplicated in this archive. The four reference observations were selected from that complete, hash-verified original reference without running Torch or changing any observation.

## Record verifier

From a checkout, run:

```sh
python3 -I -S -B VERIFY_RECORDS.py --root .
```

This checks the archive transport, every reconstructed file identity, all wire frames, decoded Owner identities and census completeness, actual failure metadata, and the original pure field comparer against the four recorded reference observations. It executes no native code and grants no source, cold-build or numerical qualification.

On the original operator host, `--host-inputs` additionally re-reads every archived absolute path, the complete fixed reference and exact interpreter, and re-executes the unchanged original operator-record predicate against both actual executions. The full host verification passed. The default portable CLI also actually exited 0 with 1,779 bytes stdout and empty stderr; its original request, output and actual report are under `declared-cli/`.

The first archive verifier contained a Python syntax error before verification. Its original complete source, the exact one-token repair, original metadata and failure are preserved in `VERIFIER_V1_V2_WHOLE_INVERSE.json` and `PRESERVED_ARCHIVE_V1_FAILURE.json`. No native run or numerical controller changed during that repair.

`PACKAGE_FILES.json` is the immutable 13-file collector snapshot. `PUBLICATION_FILES.json` covers the full publication payload, including that snapshot, the handoff, this explanation and the default CLI records.
