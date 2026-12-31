# Complete so_uget formal original3043 failure custody

This delivery preserves and independently reads the observed failure of run
52931074957, job163873770084, at head6ae9b172cc773d1ff976ec318d8083fd249adb15.
Artifact18319501950 is the complete original150,175,380-byte ZIP with SHA256
05b9edf8a44bb70f700be7d747a486ecfcb00130085a3815779da4d3c80f90c3.
The original source110, cold64 compilation and link, machine64 and bridge gates
passed. Both original3043 workers exhausted the original1200-second budget.

## Exact observed terminal state

| Client | Official completed cases | Mismatches in those cases | Worker seconds | Second native recorded frames | Complete pending request |
| --- | ---: | ---: | ---: | ---: | --- |
| matching | 128 | 0 | 1200.064826766 | 98,489 | none |
| canonical | 128 | 0 | 1200.064095771 | 84,465 | frame84,466,96:7:2 |

Both workers report timed_out true, exit_code -9, both output pipes at EOF,
empty stderr, descendants reaped, and no unexpected descendants. The matching
second-batch stream ends after a completed opcode41/status0 event; it has no
extra request. Canonical's final answered event is opcode147/status0. Its one
additional112-byte request is fully present, with SHA256
eaed97f41e0022c9a024edc6b9c9332d6cc919e22aab89360654b53906b5e587;
there is no response or partial wire tail. This distinguishes the two stop
points without inferring missing events.

Each completed first batch has byte-identical whole native/replay requests,
responses, and frames.jsonl. First-batch native frame counts are108,956 for
matching and107,775 for canonical. Both final first-batch Owner censuses have
next_node3887 and all public handles released. Second-batch latest censuses
have next_node3508 at matching frame98,466 and next_node3060 at canonical
frame84,302. These are measured historical descriptor watermarks, not live
descriptor counts. All original census records remain available.

## Complete byte scope

The original ZIP was read in full:9,031 unique members,789,195,158 uncompressed
bytes, each member's CRC,size,SHA256,Git blob identity,and EOF checked. Its
original native image is16,773,120 bytes with SHA256
468042756c234a541476062fc3240a458b546f17b412099fd20e9cf200b3d7d2,
equal to the prior actual local so_uget image.

The lossless custody contains4,790 logical files:4,785 complete original
members plus5 audit documents. It embeds all6 wire sessions, all616,416
recorded events, all4,738 original Owner census JSON files, the actual image,
complete build/machine products, completed Owner indexes, worker outcomes,
and the complete full-ZIP census. Its377,488,853 logical bytes deduplicate to
4,776 unique content members. The gzip is18,453,478 bytes with SHA256
c857ed36fcb17f9fc70fe6f583c1765476cf8ecf66b51fee21704d479254e7aa;
the complete decoded tar is284,098,560 bytes with SHA256
224e5e4219a32936b3fb46a9fbe1bd9e660db2cf823b3bfef3a39e28bed0f558.
The complete original ZIP and all individual Owner.xz images are not embedded
in this transport. Their exact full-ZIP identities are retained, and the ZIP
remains separately available through the original GitHub artifact.

JOB.log is the full7,713,608-byte UTF8 service log, SHA256
80144bf392a1f4c38734b26d9f48cda64e67401dc6c11532682134ad1e4e189b,
Git blob21531f1d505304d1cb289f3f07813e237144e642. It was independently
frozen and fully read back; it includes the95 original encoded CI file
payloads and original readback record without dropping lines.

## Recovery and independent reader

The executor disconnected before audit session93154 was collected. That
attempt has no claimed completion result. The original artifact was recovered
using a fresh reference from the GitHub artifact tool after the old reference
expired. No native execution or CI run was repeated by this recovery.
AUDIT_COMPLETE_SOUGET_RECOVERED.py completed its entire audit in23.954020516
seconds; the only recovery change is durable copying of its final report.
Both complete controller versions and their exact reversible derivation are
included. The original full controller derivation from the preceding auditor
is also included.

Run the installed independent reader with:

```sh
python3 CHECK_COMPLETE_FAILURE_CUSTODY.py --custody .
```

It checks all39 parts, gzip CRC and exact EOF, every complete unique payload,
all4,790 logical mappings, replays the read-only original wire auditor over
all6 retained sessions, and reconstructs all4,738 censuses. It does not execute
the native product. The actual independent reader passed in15.287853278
seconds under90 CPU seconds,120 wall seconds,and1GiB address space.

## Qualification and performance boundary

This is full failure evidence, not original3043 success. There is no original
per-action child CPU, per-frame latency, or dynamic journal save/restore call
count in these streams. Action counts and descriptor watermarks are exact,
but timing/call counts are not invented from them. Cross-run frame counts are
not used as a causal speed comparison. The original3043 population,24 batches,
48 native processes,1200-second worker,1300-second outer guard,4GiB address
space and original14 native resource limits remain unchanged.
