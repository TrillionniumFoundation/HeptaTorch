# L1/MSE local static code increment

This capsule contains the complete original HIA functions for a proposed shared L1/MSE binary loop, the original transform and verifier, their pure parsing dependencies, and the sealed static evidence. The original two function ABIs remain in place. One helper is added in the same owner, scan3920v1_05.

## Run the local check

From this directory, with Python 3 and an output directory that does not yet exist:

```sh
python3 -I -B -S replay_local_static.py --output /tmp/l1-mse-local-static-check
```

The checker verifies the complete package inventory, reconstructs both wrappers and the new helper byte for byte, and recomputes the original typed symbolic effect proof. It writes LOCAL_CHECK_REPORT.json and the reconstructed local functions to the chosen output directory. It uses only the Python standard library and makes no external process or network calls.

The check covers every original body cutpoint under both exhaustive mode classes (zero and every nonzero u64), with arbitrary typed block inputs and arbitrary opaque call returns. It checks 18 mode/cutpoint pairs, all 13 helper blocks, and eight zero/nonzero input-validation prefix cases. Every memory operation and floating-point call remains an ordered opaque event. The three original differences remain explicit: the output requires-grad argument, the scalar operation called, and whether the final result is recorded in the graph.

## Qualification boundary

This entry is named **local_l1_mse_whole_function_and_symbolic_effect_replay_v1**. It is a local static replay, separate from the original complete source admission and cold-build gates. It does not reconstruct the complete runtime or execute parent admissions, compilers, the linker, the native program, Torch, or behavioral tests.

The sealed prior complete-tree review describes a static preview with 4,395 functions, 64 units and 24,184 external calls. It verifies complete 82-file source and 14-file client inverses against the frozen V8 preview and actual common4392 source; 4,394 old ABIs and owners are retained, 63 other units and 4,392 other old function bodies are unchanged. These are **bound prior static receipts**, not new full-source qualification produced by this local command.

No native image or machine-code saving has been measured for this L1/MSE increment. The previously measured common image deficit remains **86,016 bytes (84 KiB)**. No source, cold-build or behavior qualification is added by this capsule. The separately prepared 4,397-function cumulative preview is outside this capsule.

## Files and evidence

- functions/before, functions/after, and functions/new contain the five original HIA files without edits.
- code contains the original transform, original verifier, and both original pure syntax/symbolic modules without edits.
- context contains the exact guard and caller bodies plus declarations used for local call-ABI checking.
- EVIDENCE_INDEX.json maps every archived role to its public member and original content identity.
- evidence contains the creator and independent full-tree/all-u64 proofs, root acceptance, original controllers and requests, and complete failure and authority records.
- HISTORY.json records all six original jobs, including the failed first parser adapter. The later correction parsed the unchanged whole program plus the new helper; it did not change the transform or verifier.
- LOCK.json fixes the complete public member set and each member's bytes, SHA-256 and mode.

Code, HIA and the main local effect/inverse proof remain exact original bytes. Public evidence containing operator filesystem locations or live execution identities uses an explicit metadata projection. Original hashes and public hashes are both recorded; every original byte and the complete projection inverse are retained in the private publication handoff. Metadata projection does not change HIA, mathematical literals, or the success/failure outcome. Public job IDs, nonces, invocation and machine identities use consistent explicit placeholders throughout the history and nested transport records. Original identities and complete original byte records remain only in the private publication handoff. Full exit states and the parser failure remain in public history without changing their outcomes. No failure is reclassified as a successful test.

This package does not modify or execute the stopped F64, high-rank, geometry or VM routes. Existing shared guard/caller bodies are included only as unchanged scope evidence.
