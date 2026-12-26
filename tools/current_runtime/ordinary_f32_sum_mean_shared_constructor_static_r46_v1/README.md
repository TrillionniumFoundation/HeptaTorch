# Ordinary F32 Sum/Mean shared constructor — finite static package

This package preserves the existing `sd_sum_tensor` and `sd_mean_tensor_r46_v1` ABIs and shares their complete constructor body inside owner `scan3920v1_27`. It is an independent candidate on the frozen 4410 source baseline.

The original functions differ only in their name and final `record` kind. The wrappers supply 47 or 63324 to the new 8-parameter helper `capacity_f32_sd_reduce_tensor_body_r46_v1`. The helper carries that value through the original successful edges. Its largest block has 9 parameters; the original limit is 16.

## Run the local replay

Use a fresh output directory outside this package:

```sh
python3 -I -B -S replay_local_static.py --output /tmp/r46-sum-mean-static-check
```

The command uses Python's standard library. Assertions must be enabled. It writes the two wrappers, shared helper, complete owner source, reproduced 22-block effect proof, and a local report.

The replay verifies the exact package file list and hashes; runs the original transform and independent verifier; compares every original block's ordered effects and branch/return boundary; checks the complete function and owner inverses; checks the full 3 caller bodies and 4 original call sites; and parses both recorded ELF objects using the unchanged original ELF inspector. It also verifies all 11 original measurement utility functions and the complete projected controller/request/launch/contract inverses.

The replay does not launch the HIA compiler, linker, runtime, Torch, a source admission, a full cold build, or a behavior test. It does not recreate the historical measurements.

## Complete semantic boundary

Both original functions contain 11 blocks and 17 static call events. The proof treats every opaque call result, including every read, as independent. All input values range over their complete original types; the proof uses no sampled tensor values or repeated-read stability assumption.

The original dtype rejection, `to_view_public`, `valid_f32`, rank guard, axis and plan checks, allocation, Saved metadata, execution, workspace clear, `record`, and failure order remain. Geometry and floating-point implementations remain opaque and unchanged. Both old 7-parameter ABIs, all old import slots and export order, and the other 111 owner functions remain. The sole addition is one same-owner helper/export.

The full frozen-runtime incoming-call inventory records three calls to `sd_sum_tensor` and one to `sd_mean_tensor_r46_v1`. The complete original callers are included. The local replay verifies those recorded caller bodies and their owner-local sites. The metadata index of the frozen parent is included for provenance; this finite package does not restore or admit the complete 82-file/14-client parent tree.

## Recorded compiler measurement

One original before/after measurement used the pinned 729,088-byte compiler with SHA-256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`.

| Measure | Before | After | Change |
|---|---:|---:|---:|
| Owner executable sections | 836,462 B | 832,862 B | -3,600 B |
| Complete owner object | 955,320 B | 951,968 B | -3,352 B |
| External relocations | 958 | 951 | -7 |
| Original two target symbols, plus new helper when present | 8,974 B | 5,374 B | -3,600 B |
| Owner signatures | 241 | 242 | +1 |
| Owner HIA instructions | 7,501 | 7,452 | -49 |

The before object is byte-identical to the historical frozen 4410 owner object. The two old symbols become 333 bytes each; the new helper is 4,708 bytes. The other 111 original symbol sizes are unchanged.

Both compiler children exited successfully with empty stderr. Their original budgets were 120 seconds each, within one 330-second / 4-GiB outer job with Nice 0. All 14 original limits, FIFO setup restrictions, and the original measurement functions remain bound. Both exact ELF byte streams are included in zlib/base64 form.

These are isolated owner results. The candidate has not been composed with the separate query7, query8 or owner15 optimizations. No full image size, full stack-path qualification, complete cold build, behavior score, or closure of the 16-MiB image limit is claimed.

## Provenance and history

The four directly associated original jobs—frozen-scope read, finite static proposal, measurement preparation, and actual measurement—each completed successfully. Their complete six durable runtime files are included with a consistent public identity projection. There were no failed candidate or measurement jobs, and no unrelated candidate failure archives are copied.

Original job IDs, launch nonces, host names, and private paths use consistent public placeholders. Original numerical values, exit statuses, resource values, and measurements are preserved with Python integer JSON parsing. Original transform, verifier, parser, HIA, effect-proof and ELF bytes are unchanged. The private handoff retains the complete original and public bytes and their mapping.

Original control-inverse offsets are retained as archival metadata. Separate public inverses are derived from the complete projected endpoints and are executable local checks. Public runtime witnesses retain their original content hashes; the history descriptors distinguish those original identities from projected-file identities.

`LOCK.json` binds every package member. `REPLAY_CONTEXT.json` defines the exact roles and compression. `HISTORY.json` binds the four original job records. Privacy scanning covers stored, decoded and nested JSON/hex/base64 content with no exemptions.
