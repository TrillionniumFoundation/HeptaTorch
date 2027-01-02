# Cat/Stack microbatch accumulation: fixed reference and actual native delivery

The new native process **39340 passed all 4 cases and 36 stages** against fixed Torch 2.15.0+cpu. Its complete streams contain 14,480 frames, 36 successful public Owner audits, 12 newly constructed Cat/Stack graphs, 12 backward calls, 36 complete graph-query cycles, and 171 ordered root-parent queries. The terminal records exit 0, both EOFs, a reaped worker, complete cleanup, 21.976830 seconds of child CPU, and 24.945917761 seconds elapsed. The original 90 CPU / 120 worker / 150 outer / 2 GiB limits remain unchanged.

## Fixed ordinary cases

The four F32 cases cover repeated Cat inputs with a non-differentiable operand; Stack of repeated scalar inputs; Cat of fresh transpose/narrow views, including a gapped source; and Stack with empty tensors. Each case constructs a fresh graph three times over the same leaves. The first two backward calls accumulate gradients, then public `grad = None` resets the leaves before the third backward. The tests retain the earlier gradient objects and all three outputs and graph wrappers. Complete snapshots compare values, storage geometry, versions, gradient identity, retained-gradient contents, ordered parent occurrences, repeated-parent identity matrices, and `None` edges. No Python numerical implementation supplies candidate results.

The complete plan is preserved in `original-preparation-and-failures/PREDECLARED_MICROBATCH4.json` inside the archive. These results qualify the fixed ordinary F32 cases; they do not claim all dtype, rank, arbitrary graph, or Owner behavior.

## Reference history remains explicit

| Execution | Actual result | Boundary |
| --- | --- | --- |
| 46327 | All four case files and 36 observations were written, then the final site audit exceeded the original worker wall bound | Resource FAIL; never promoted to a complete reference PASS |
| 30609 | Worker resource FAIL during Torch import after the complete initial site audit | Outer terminal was not captured after reconnect; exit, EOF, and cleanup remain UNKNOWN |
| 66881 | Complete 15,400-file / 794,430,212-byte copy of the fixed Torch site | Same content, new physical identities; independent copy budget |
| 86873 | Complete fixed reference PASS, 4 cases / 36 stages, both whole-site audits | 22.585001 child CPU / 26.522279931 elapsed seconds, original reference limits |
| 39340 | Complete actual native PASS, 4 cases / 36 stages | Original application limits, distinct new execution identity |

All four complete reference case files from 86873 are byte-for-byte equal to the files captured before the 46327 timeout. The new complete terminal and final audit are separate evidence. The zero-byte preparation file left by the Library ENOSPC event and the 30609 terminal-gap record are preserved among the originals.

## Exact executable restoration

The original `/tmp` native d690 bundle disappeared during reconnect. Process 51557 independently restored all 123 fixed archive pieces and 381 members using the unchanged original restorer. It passed in 7.119581 CPU / 10.145721472 elapsed seconds under 60 CPU / 90 wall / 512 MiB. The original source, all 64 objects, complete MACHINE proof, and image bytes were checked, including all 116 native input roles and 326 MACHINE roles.

The application image remains 16,666,624 bytes with SHA256 `94049df15eb5ae195a4a80b721fff2d0c15fb86a32bb6c10a59e0e2403f9943d`; its runtime remains d690c378 and the complete fourteen-file client remains unchanged. A new explicit binding records all 316 application inputs and the complete old/new binding inverse. No old physical identity or application result is inherited. There was no recompilation or rerun of the original 48631 build, 59835 MACHINE readback, or 91824 application.

Application preparation 17395 passed in 7.407057 CPU / 7.821819641 elapsed seconds under 10 CPU / 15 wall / 256 MiB. Its only worker changes identify and validate restored provenance. The complete public scenario, observations, native I/O, cleanup, client, fixed reference, and all limits are preserved; full source and request inverses are included.

## Complete custody and independent replay

Seven `capsule/parts/` records reconstruct a 1,249,377-byte ZIP, SHA256 `0f177a40fb92fd6f7e6ad12646f36e69b4a689cd161d5fb6e5bb2e5407d0ffc7`. It contains **183 members: 182 original files totaling 14,029,465 bytes plus the complete manifest**. It includes the failed attempts, all reference and application controls and inverses, the unchanged client14, all actual reports and terminals, and every raw native stream.

Independent readback 12330 checked every member, CRC, DEFLATE EOF, length, whole hash, mode, and original-byte mapping. It compared all 36 complete observations again and invoked the original pure frame auditor over all 14,480 saved frames. Its complete recomputed wire results match the original recorded results.

Portable readback 80247 started with only the seven transport records, INDEX, and MANIFEST, without an existing ZIP. It restored the same originals and passed the same checks in 2.182885 CPU / 2.242228904 elapsed seconds. The complete 800,643-byte observation-and-wire proof is byte-for-byte equal across both readers. These operations read saved records; they execute no native application, Torch, or source VM.

Restore with `READ_COMPLETE.v2.py --index <installed-prefix>/capsule/INDEX.json --output <fresh-directory>` under the original `RUN_BOUNDED.py` with 30 CPU / 45 wall / 256 MiB. Original absolute paths and an existing ZIP are not required. The reader imports only archived pure observation and frame-audit helpers, not the candidate client or image.

The separate d690 native custody ledger is `41a060299ddc9aa33a5dbc9ad9483c54b1e4bb53`. The complete site-localization ledger is `d132138413ca0673214b3e22b74714d9bcba1950`. Their full payloads are referenced, not duplicated here. Raw JSON bytes preserve original 64-bit values; new physical identities use decimal strings. No aggregate cgroup qualification or broader PyTorch compatibility is claimed. Root remains the sole main/ref writer.
