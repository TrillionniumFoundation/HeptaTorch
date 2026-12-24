# Empty descriptor-page reclamation: completed-work handoff

Status: candidate requiring further review. There is no new native compilation, execution, numerical qualification, or publication approval.

This document and HANDOFF.json preserve work completed before the automatic-review interruption reported by root. This handoff performs no new candidate execution, input generation, protocol testing, CI action, or ref change. Root owns subsequent implementation and functional acceptance.

## Fixed candidate files

| Relative path | Bytes | Git blob | SHA-256 |
|---|---:|---|---|
| `before/ua2019_entry.hepta` | 22169 | `afbd0e0e03a736885878aa4f84d3ca1df5415d85` | `ae9eaf9b22503c122dcc47ac2c34f8eca60b3a528352711a9a795ac5eed505c0` |
| `after/ua2019_entry.hepta` | 56722 | `7b7e11a4454263a1baf3c5134dd8f011c6992ca7` | `63aedb01fc90ecc9ad9f58df396ae9cab8f75bfdb141e55f0e7cdd7c48190fd2` |
| `build_entry.js` | 10952 | `b7be7e80aeae2e3ab6c8de1dad504825aea7ec12` | `0eabf6a6d237ee32d2ec8f70769dff8a0c936e5c721b1f8f8f1ba01a15d300e9` |
| `source_interpreter.js` | 4655 | `eef3b211b7fb06a5657c064e4bc9bb9da19859ee` | `096a0eaa9bbb90f2055abb9e30f2ab7bf4e4726e4f1cdba701eb164eea3618d3` |
| `check_entry_types.js` | 3528 | `3fe6faab50385d076f4474d8e452eb1e85f2618d` | `86be3b9a8037156f5d9fcfa6811a1fea74aa0186da734d5a98a4357854f89ca8` |
| `source_controls.js` | 5616 | `666fb60069a6689ad66dae8492576c6a68609485` | `f8f1817085c281bc0998d79762dcd2c721511d5607ec87a23aa69b310b4840ac` |
| `source-observations.json` | 83311 | `c99ab9191b1d29b51767034158bfe958adc2cb02` | `bcb11d4d73695f9f95a5488d1702c02eefbc12c07670e55d3d6d2cca0b56c6a8` |
| `after/scan3920v1_28.hepta` | 562480 | `666693f12657a24b8d443d77b5b0d0ecb01de22a` | `60f26290c7676da793bb78b386bbd7ee9563e22876ea14864bfe0987e72495dd` |

All paths above are under `continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/`. The generator replaces the one complete original `ua2019_entry` success-tail block and checks the complete inverse. The whole unit is derived by that exact function replacement. Imports and the 256-signature unit limit remain unchanged.

`source_interpreter.js` is the final existing 4,655-byte version eef3b211, including unsigned checked division and remainder needed by original GC functions. It supersedes the earlier 4,414-byte interpreter 9ea50916 for this handoff. It is a SOURCE interpreter, not the HIA compiler or native executable.

## Original material

- Complete original unit: `continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/source70/tools/current_runtime/source/units/scan3920v1_28.hepta`, 527927 bytes, Git `e3f0309325a392e851460e474789c0df037a2daa`, SHA-256 `5461f65fa05bb9e6e55c02a23beae0dec6db743fbb758f314997bae7a51ecefb`.
- Complete original runtime: 14,593,108 bytes, Git `6fa07727fc7e885894116b6521361646363eee58`, SHA-256 `fb2ebdcbb20c661ef14749d835cd3b27fcbbf852f3f8ff297baac1fcd7852dbb`.
- Original-runtime transport manifest: `continuation/current_core_joint_repairs_v1/aggregate-hosted-readback-v1/parts.json`, Git `b5c08ace733f1ab92cbd057a13f254ab436422a8`, 8821 bytes, SHA-256 `c3042bc779b7b39463da16358f19821fbbb449fb55572c98d9121a00de63b610`. Its 21 complete pieces concatenate without separators and were already checked against the whole original identity.
- Original ownership/source proof: `continuation/f64_normalization_saved24_output_alias_v1/original/SOURCE_PROOF.current4211.json`, Git `02dc8f20a82f34f248270298a7090c14f2583256`, 308262 bytes, SHA-256 `a1ba576beebfd977ac743924f5bf742011ab8544c044e22287197edecc4e8c88`.
- Thirteen complete original-function packets and their exact identities are listed in HANDOFF.json. They include GC, allocation, release, reset, public command boundaries, and Saved helpers. Packet scopes remain explicit; individual packets are not claimed to be recursive closures.

## Actual failure that motivated the candidate

Run 51649932442, job 159653109477 ended after clean child termination with the existing eight-table cleanup assertion failing. The complete Owner had counts `[0,1,0,0,0,1,0,0]`: one descriptor-page Storage and its allocation Hold. Geometry holds were empty. Both descriptor nodes were dead. The page occupied 172,032 bytes of a 262,144-byte pool.

The complete original Owner is 436,880 bytes, Git `7963ee4d79b54244cc23fca39c4a2b80afa1186d`, SHA-256 `8be2434f2891fa3103b81bd74566a628de51bf51bacaa0d5c8014f510dcce208`. Failure JSON `0285d7f7791a2bff7bfedc2cf84fd947ae032107` contains the complete 670-byte gzip payload. The independent exact-word file is pinned in HANDOFF.json. The old terminal/log budget remains closed.

Global word 8 was 3, reset counter 32 was 0, reset boundary 40 was 0, and creation counter 120 was 2. Word 32 is a reset counter; it is not the per-node creation identity stored at descriptor offset 320.

## Candidate behavior

The candidate runs only at the existing successful HTORCH03 frame tail, when every record is public release opcode 41 or opcode 147/version 1/query 5. It requires zero selected transient fields and zero reset boundary. Every live Owner row must be a descriptor-page Storage or ordinary allocation Hold. It checks complete page pairing, generation/live lookup, unique pages, allocation sizes and reference counts, and eight live/reference fields in every descriptor of each allocated page.

Only after those checks does it invoke the original extent-release implementation, clear the same 56 bytes that the original slot-drop operation clears while preserving each generation word, and clear both page-directory entries. It then sets nextnode to 1. A reset counter of 0 becomes 1; every existing nonzero reset counter is retained. Creation counter 120 is retained. Ineligible states take the original success return with the complete Owner unchanged.

This is an explicit semantic change. Public object statistics expose nextnode minus one; they change after reclamation. The first implicit zero-boundary seal changes subsequent reset-counter observations. Some dead positive raw reset requests change from error 6 to error 7. These differences are not claimed to be equivalent to the original implementation.

## Already completed SOURCE observations

- Complete function type/SSA check: 843 checks, 90 blocks, 1,381 SSA values, 616 instructions; original 256 unit signatures retained.
- Tail controls: 64 observations, comprising 7 reclamations, 56 complete-state-and-reply preservation cases, and 1 original extent-release failure. All 38 new blocks were observed. These executions began at the existing success block b64, not at the full native entry.
- The actual Owner source replay changed 22 bytes, cleared all eight live-table counts and page pairs, retained every slot generation and creation counter, and merged the free extent to `[0,262144]`. Its complete resulting SHA-256 is `e220f3c4ab932c14b5b072e5e79caf5387c74c0b104dfc29556db1fe7fbef579`. All 22 byte differences are in the fixed source-observations.json.
- Existing reset/reuse data: 28 complete original graph_reset observations and 6 old Tensor/Saved-token lookup observations. Their complete recorded values are preserved inside HANDOFF.json. No additional execution occurred during this handoff.

| Existing SOURCE scenario | Original | Candidate |
|---|---|---|
| Actual empty graph, reset(0) | Success; nextnode 1, reset counter 1 | Success; nextnode 1, reset counter 2 |
| Actual dead boundary 1 or 2 | Error 6 | Error 7 |
| Create a new published scalar after cleanup | Node 3, birth 3 | Node 1, birth 3 |
| New positive boundary in that sequence | Boundary 3 fails on old dead node 1: error 6 | Boundary 1 fails the sealed zero boundary: error 7 |
| reset(0) after the new scalar | Complete original GC succeeds; counter 1 | Complete original GC succeeds; counter 2 |
| Fresh live node 1, with no prior empty-graph reclamation | reset(1) succeeds; boundary becomes 1 | Same; live Owner prevents reclamation |
| Nonzero reset boundary | Original reset behavior | Reclamation is skipped; original behavior retained |
| Existing counter UINT64_MAX - 1 | reset(0) succeeds to UINT64_MAX | Same counter transition |
| Existing counter UINT64_MAX | reset(0) errors 8 | Same; automatic reclamation does not increment the counter |

These are finite SOURCE observations, not native execution or an assertion that all raw-reference consumers have been reviewed.

## Work remaining with root

1. Finish the bounded cross-frame raw-node/header review. Existing public Tensor and Saved generation checks are not a substitute for checking every relevant raw-node consumer. Computed addresses and all extended opcodes remain outside the completed global claim.
2. Decide whether to accept the declared reset/statistics changes. The alternative that preserves nextnode requires complete missing-page protection in scans and raw-node validation. Returning an unguarded zero pointer or implicitly reallocating pages in a read path is not a completed alternative.
3. Prepare the complete production apply/manifest/call-count integration for the selected original image. The current handoff contains a whole unit and single-function generator, not a completed SOURCE70/53-unit production package.
4. Compile and run fresh images through the original strict gates. Keep cb843 cleanup and the eight-table zero assertion unchanged. Preserve the original None before controls and 28 cases/46 backward calls, plus the selected-input 35 cases/57 steps/48 backward calls where that successor is used.
5. Preserve failures as failures and retain complete Owner/transport evidence. No compilation, resource-lifetime, or numerical qualification transfers from earlier images.

## Handoff manifest

`continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/HANDOFF.json`

- Git blob: `68de5aa40843cbc8bb6f7659c4ea773c1fa9de3d`
- Bytes: 35932
- SHA-256: `1f2ece92452641d7677bce4ae43a13d3d52291092692d082d53e000505291822`

The manifest is data only. It contains all fixed file identities, original evidence identities, the completed reset/reuse observations, and explicit unfinished items.
