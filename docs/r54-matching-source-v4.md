# Matching Graph request integration and actual SOURCE v4 execution

This change preserves the complete v4 integration, its actual materialization, and its failed full SOURCE execution. The current client is the matching endpoint with a 199,341-byte `_tensor.py`, SHA256 `71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d`. It does not silently substitute the later 199,374-byte matching-plus-copy client.

## Graph request repair

The Graph lifecycle adapter now derives the current 896-byte `_graph_request` from the original 638-byte request by accounting for the three exact failure-state updates, then constructs the original 243-byte baseline adapter. Its complete forward and inverse relations preserve the entire original Graph model and comparison population. The current complete Core is 105,232 bytes, SHA256 `74b63b89b8fdcc6d1acc697ca489a154b0b2d6cc8c081c6014d78ebf0f22d928`; its whole-source inverse is included.

The prepared Query v4 delivery contains all 56 files, 7,944,251 bytes. Root independently read every complete Git blob. The two `.xz` fixtures are included as the exact original binary objects: full base64 retrieval, byte length, SHA256, and Git object SHA1 were independently checked. No fixtures, numerical expectations, or comparison populations were removed.

## Actual preparation results

Query materialization job `1a2c6e13fd1-49c7-21f1b` succeeded with exit 0, no timeout, and complete durable output. Its full 42,718-byte materialization report has SHA256 `04a82eb234583a9f012f1e8139317ffc6b36c6c2d62d211a99b24ed4571021fe`; the 17,765-byte Query binding has SHA256 `29dfb3c130c7247e1fcbbd137d0f0a489221c2390e751a4bad030fd8c5026eed`.

The 14-input preload job `1a2c6ed1cca-49c7-2217f` succeeded under the original 15-second CPU / 30-second alarm / 35-second outer / 256 MiB bound. Its 11,445-byte actual report has SHA256 `d7191fe192c351548f0c2eaa1ce98140ebbf855ece9fb9a8e34ac323f21e5dca`.

The final 27-file installer job `1a2c6fb437c-49c7-22438` also succeeded under those unchanged bounds. Its full 1,080,163-byte report has SHA256 `555ae234ba6c6075bb87f6b97a00a006ec06a710b1b42c33787f1947eaddffd2`. Root retrieved all seventeen version-bound pages and matched their full digest, exact file version, initial/final file information, and EOF. Original integer lexemes are retained in the raw evidence.

Root independently checked all 1,056 actual ordered reads: eight complete preload parts and both full passes over 524 fixed inputs. Every byte pin and all five original version fields match between the two passes. The 532 pure reads, seventeen whole-source inverse relations, four exact Query copies, sixteen Python AST checks, and all 27 output names are retained. Preparation success alone grants no full SOURCE admission.

## Full SOURCE v4 failed before Core execution

Actual job `1a2c700b087-49c7-22571` ran the frozen original entry with the unchanged 180-second inner / 2 GiB and 420-second outer limits. It terminated with exit 1, no timeout, and complete durable stdout/stderr. The inner stage took 8.886298933 seconds. It completed the input and full-110 composition phases, then failed structural admission; the complete Core population was not executed in this attempt.

The top-level report is preserved as the actual 3,560-byte file, SHA256 `4cb35a4ebbdd007ffe0d7eadae24b6bb81384812ee5a4b581f3f10c81052ad24`. The original launch, START/STATUS/STREAMS, handoff, receipt, stdout, and artifact index are included. No old PASS was substituted, no failed process was replayed, and no gate is marked closed by this result.

The complete inner report (3,206 bytes, SHA256 `d56fff0e61ed00fbbbb5746c4fe207ea0f268604a6b017901206dad0b2f1c1f8`) identifies `CURRENT_TARGET_INTEGRATION.py` rejecting `whole frozen matching revision contract`. Its whole current request hash differs from the helper's frozen expectation. The original before/after report reads and the actual missing-Core-child response are included. The subsequent repair targets propagation of the exact updated matching-revision contract into the shared helper. It must keep the original computation and rejection predicates and execute a fresh full SOURCE attempt. Cold/native/complete-model qualifications remain separate.

## Files

`tools/current_runtime/r54_matching_source_v4/` contains the full Query delivery, nineteen preload preparation files, twenty installer preparation files, complete original process evidence, full actual installation report with all raw pages, Graph Core adapter and inverse, and the failed full SOURCE outcome. The existing v3 evidence remains intact.
