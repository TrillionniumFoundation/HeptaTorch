# Three exact official source-success receipts

This package preserves the complete official run/jobs/artifact metadata, full job logs, every complete single-line JSON record without filtering or normalizing the original JSON payload, and exact immutable executing-source snapshots for three completed source jobs.

| Run | Exact head | Source job | Complete log bytes | Raw JSON records | Scope |
| --- | --- | --- | ---: | ---: | --- |
| 50165541484 | 11593b6a46101fb8f62232fe353678dc9a812140 | 154699632732 | 6,737,611 | 108 | Old inactive short32 source gate |
| 50151794609 | c11387ad14a1369bc8cd45030c2493f0a0a8d091 | 154651125652 | 49,196 | 1 | Full3104 groups source gate, native HOLD |
| 50154504927 | 94c154e2ae282c70be5a3341d99fd9ecb5869278 | 154660684328 | 59,515 | 4 | Old inactive guarded2487 pure-join source gate |

The original pure replay job 154709399921 is explicitly **skipped**, with no steps. Its source-job success is not a pure-replay success and is not transferred to active run 50167447750. The old short32 contract is inactive with a null discovery lock; its success does not qualify the later activated short32 application. Full3104 source success preserves 194 sessions, 3,104 graphs and 24,832 backward obligations, while native activation remains false following the recorded same-image first16 failure.

The three whole logs total 6,846,322 UTF-8 bytes. All 113 raw JSON records are retained. The long short32 log and raw JSONL are split into complete text parts with exact contiguous text/UTF-8 offsets and whole SHA-256 manifests; join them without separators. BOM and original Unicode are retained. The short32 log contains 105 encoded export chunk records for eight named files; they are retained in full but are not decoded into a new complete source-check receipt by this package.

Official artifacts are 17169782355 (42,058,272 B / 43db7dae91cfccae797ae0ab49dc23a1ce050e2f7b7b5f039798d9f5382113dd), 17165599755 (5,081,285 B / 1189acd3a80507dc1066527af0f02123dcd4ac9553ef50a378ea3c76d6be9d06), and 17168533460 (48,975,482 B / 45182f57e1cec14aae56610da18b3b510d82442c93403a09a70b7745c540b7ff). These are complete official **metadata identities**. No ZIP, TAR or archive member was downloaded in this receipt collection. Runner-reported archival observations remain inside their original raw logs.

All successful run/job metadata was retrieved again after log/source collection and remained byte-identical. The 40 complete executing-source snapshot files comprise all 13 old short32 receiving files, all six old pure-join receiving files, and all 20 groups local files plus its standalone source workflow. Inherited inputs remain exactly declared in those complete contracts and ledgers; this package does not claim a fresh read of every inherited HIA source or old archive member.

`verifier-inputs.json` gives every exact path and immutable expected run/head/job. Evaluate the included identity helper, extractor and verifier as JavaScript expressions. Call `verifySourceReceipt(input, helper.identity, extractor)` after reconstructing any text parts. Its complete result was computed from all three actual logs and equals each saved `complete-source-success-receipt.json`. The verifier does not invoke Python, native code, Torch, or Actions. No ref was changed and no old failure was reclassified.
