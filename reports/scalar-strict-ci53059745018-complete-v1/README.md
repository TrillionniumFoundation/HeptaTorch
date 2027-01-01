# Scalar strict CI 53059745018: complete independent evidence audit

The fixed official run completed successfully, and an independent execution of the unchanged pure audit component passed. This directory retains complete critical bodies and an actual Git-to-filesystem restoration, rather than relying on report summaries.

## Fixed official execution

| Role | Fixed identity |
| --- | --- |
| Run / attempt | 53059745018 / 1 |
| Head | 997b01f442ffc7dcd10a81d1599821747114a9c0 |
| Job | 164301574494 |
| Artifact | 18373782175 |
| Complete artifact ZIP | 290,372,804 bytes; SHA256 6aa20893c3a993691a4fbe311aeec1276ec8803fcdc77ff0f8aa8c4992f270e3 |
| Complete ZIP population | 1,452 members; 662,667,853 decoded bytes |
| Original complete job log | 39,082 bytes; SHA256 35288e94ac480458859dc017cc26b81e4aa061e1fdf83e8872651057273fe2ea; Git 7b49ffcf3d76522aacca1292d1be323dad523c3f |

The raw run, job and artifact API responses are retained under api/. Their head, attempt, conclusion, artifact identity and digest were checked independently against the downloaded ZIP. The original job log is preserved byte for byte.

The official audit took 17.257921123 seconds; its worker took 17.102492929 seconds. The actual service was heptatorch-current110-scalar-runtime-readback-53059745018-1, with parent PID 2656 and worker PID 2659. The complete source and resource review binds that exact service, the observed systemctl output, original 1,500-second inner and 1,800-second outer limits, aggregate 4 GiB, nice 19, no CPU quota at the service or checked ancestor, unchanged zero memory events, actual pipe EOF, worker reaping and terminal cgroup membership. These are observations from the official CI. The independent local byte audit does not claim a local cgroup admission.

## Actual independent review

INDEPENDENT_EXTRACTION.actual.json records a second complete read of the downloaded artifact: every member was checked for CRC, complete SHA256, Git blob identity and EOF, against the full original census. The 6.301760781-second extraction retained all 1,452 members.

INDEPENDENT_REVIEW.actual.json records an actual 32.958729263-second execution of the unchanged 57,856-byte audit component:

- Original auditor Git 052823e77c8eb3a3232477120f75c838393d2f9d; SHA256 26137f11704b62aa675550cb8ac34f3bd842cd7cc7cc578df1a53b05ff8160f9.
- Only its pure audit_complete component was called. Its cgroup-gated main was not called. An audit hook prohibited process and network execution; no prohibited attempts occurred.
- Independently fetched Git bodies at the actual run head supplied the original main20, live21 and audit10 contracts plus manifests: 53 unique files and 1,009,388 bytes. The archive was compared with these separate Git-origin bodies, not with another alias of itself. Before/after identities were checked.
- COMPLETE_SOURCE_RELATIONS, COMPLETE_ORIGINAL_RESOURCE_REVIEW and COMPLETE_PROOF_AND_POPULATION_REVIEW were reproduced byte for byte.
- All 30 stdout/materialization refusal controls actually executed. Their complete structured inputs, mutations, restorations and refusal results match after replacing only the differing local fixture-root prefix in the error field. Full original and independent tracebacks are retained. Traceback byte equality is not claimed.
- The complete 144,870,543-byte original readback ZIP and nested 45,947,465-byte runtime ZIP were audited, with 1,288 and 897 complete members respectively.
- The original source forward/inverse relations were checked in full: four proof-output scope edits, four stdout-protocol edits and nine downloader edits. The original capsule limits, resource budgets, computational source/native65/machine64 blocks and production boundaries remain unchanged.

The earlier stdout repair history, failed run 53038038595 and head d33816634854e153fbb5802af9fe0f6aec0c5925 remain in the retained source contracts and inverse evidence. This audit does not rename that historical failure as a success.

## Complete semantic evidence

All seven original gzip JSONL proofs were read to complete CRC/EOF and parsed in full: 13,069,682 compressed bytes, 327,312,701 decoded bytes and 220,761 rows.

The positive proof has 105,220 rows, including 41,502 complete frames, 83,004 Owner endpoints, 14,796 real C10 matrix rows, 3,540 full exceptions, 4,608 default transitions, 4,608 rollbacks and 7,392 source-protocol refusals. The original 50 Owner refusals, 292 new mixed frames, 24 foreign refusals, 48 framing refusals and six unknown refusals remain present.

The six complete source-defined refusal capsule ZIPs and their proofs are retained:

| Refusal fixture | Complete proof rows |
| --- | ---: |
| duplicate-missing-protocol-frame | 20,919 |
| extra-Owner-byte-outside-default | 20,919 |
| failed-frame-Owner-pointer-changed | 7,599 |
| packed-default-self-consistent-wrong-prefix | 28,371 |
| record-count-outside-immutable-request | 148 |
| same-code-protocol-label-replacement | 37,585 |

All 46 original producer inputs remain byte-identical. Each mutant capsule was fully checked against the complete positive capsule: declared changes/removals and every unchanged member were bound to their whole original bytes. The positive and all six negative capsules each retain their full 277-member population. Original native65/machine64 evidence is preserved as historical input; this review launches no native or model process.

## Lossless carrier and actual Git round trip

carrier/BODY_MANIFEST.json lists 693 complete logical entities, totaling 142,968,294 bytes. Content deduplication stores each identical body once: 278 unique bodies, totaling 104,937,467 bytes. The carrier includes:

- All formal-audit and preflight files.
- All formal-readback proof and refusal files.
- The complete positive and six negative capsule ZIPs.
- Complete critical custody/resource reports and streams.
- All 53 independent Git-origin input bodies.
- Every independent review output and both complete sets of actual stdout-control fixtures.
- The full original artifact census and independent Git bindings.

The 105,758,720-byte TAR is compressed as one CRC64-protected XZ stream: 16,497,492 bytes, SHA256 b9f2fd75ebcc8273c17eeb5980e93b172706b9591c3fb2386c12fe7651c4b646. Its 63 serialized parts each carry an exact offset, complete raw-part digest and whole carrier identity.

Every serialized part was created as a Git blob, fully read back through the Git connector and materialized from the returned Git body. COMPLETE_GIT_ROUNDTRIP.actual.json records the subsequent actual 4.490813287-second restoration: all 63 Git identities, every compressed byte, single XZ CRC64/EOF, full TAR identity, internal/external manifest equality, all 278 object bodies and all 693 reconstructed files passed. Each logical file was written as an independent single-link file and completely reread.

From this directory, restore all critical evidence into a new output directory:

~~~bash
python3 -I -S -B controls/RESTORE_CARRIER.py \
  --input carrier \
  --git-bindings carrier/GIT_PART_BINDINGS.json \
  --git-bindings-bytes 35294 \
  --git-bindings-sha256 729997e72168ccea123fc5c6638086807e407b8b5faba7cdb0efe2c56965ecbc \
  --output /tmp/heptatorch-scalar-strict-complete-restoration
~~~

The restored tree separates original/, independent-git/, independent-review/ and evidence/ aliases while preserving every body unchanged. The frozen builder and restorer are included under controls/.

## Exact custody and qualification boundary

The whole 290,372,804-byte official artifact, the whole 144,870,543-byte readback ZIP and the whole 45,947,465-byte runtime ZIP were actually downloaded/read and audited, but those three complete ZIP carrier files are not included in this Git transport. The complete census and selected critical bodies are included. Repeating the entire outer/nested archive audit requires supplying those exact original archive carriers; the critical-body carrier alone is not a substitute.

This package adds evidence custody and independent validation. It does not admit a new combined image, qualify a runtime or application, establish fresh65 for a new candidate, grant whole-frontend/Core/full-SOURCE acceptance, change production defaults or the registry, or claim that the full PyTorch rewrite is complete.
