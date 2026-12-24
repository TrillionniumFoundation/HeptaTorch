# Empty descriptor-page reclaim: bounded header and token review

This peer reviews the fixed original 6fa source and the 7b7e ua2019_entry candidate. It identifies no additional concrete blocker in the listed producer/consumer paths. It does not qualify the candidate's native execution or prove every computed address or extended opcode safe.

## Whole-source basis

The reviewer concatenates the 21 original physical parts by exact byte offset, then verifies the whole 14,593,108-byte aggregate against Git blob 6fa07727fc7e885894116b6521361646363eee58 and SHA-256 fb2ebdcbb20c661ef14749d835cd3b27fcbbf852f3f8ff297baac1fcd7852dbb. It extracts all 4,211 complete function bodies and checks ownership. The 835 functions in the earlier eight-part header candidate packet are independently reselected and compared in full.

The review has already run in hosted JavaScript over 35 whole input files, totaling 20,374,761 bytes. It did not run CPython, HIA, a compiler, or a native process. It did not request Actions logs or artifacts or write a Git ref.

## Concrete findings

- Header 3840 is an internal raw target node. Header 3816 and 3824 are Storage and Version tokens. These are real cross-call scratch fields, so an absence-of-raw-cache claim would be incorrect.
- All direct incoming_construct callers in the complete original source are tanhshrink_previous_incoming_merge_edge and silu_inplace_previous_incoming_merge_edge_v1. Both use and test the current incoming_describe result before constructing. The 17 reviewed describe/alias functions clear their own successful branch's 88-byte scratch, or call an initializing predecessor first. No concrete consumption of stale cross-frame scratch was found in this chain.
- Public Tensor entry validates kind 1, slot generation, storage/version validity, descriptor liveness, exact descriptor handle and public count. A raw integer node ID of 1 has kind tag 0 and fails the Tensor lookup. Saved and private Hold access start with kind 5 and kind 6 lookup. Slot drop preserves generation; allocation increments it and rejects exhaustion.
- Header 4016 contains a Saved token. The query checks so_saved_live before exposing a corresponding source. The f64partial paths preserve this token, not an unvalidated raw node pointer.
- Metadata's birth/history identity uses descriptor +320, descriptor +632 and global clock 120. It is not the reset counter at header 32. The candidate preserves clock 120 and slot generations.
- Header 4064 is the original deterministic/fill bit field. The variable name session_mode_legacy in initialization is not a proof of raw-handle isolation.
- The candidate explicitly changes nextnode statistics and reset behavior. In the captured all-dead state, reset boundaries 1 or 2 change rejection from status 6 to status 7 after nextnode becomes 1. Its nonzero reset counter also restricts subsequent positive boundaries. This peer does not call those observations equivalent.

## Exact address index and limits

The finding preserves every same-basic-block fixed address in 128..4095 for the exact direct accessor set: 181 putw writes and 138 reads. The read set includes getw and 38 complete-body copies after only the function name is normalized. The extra six reads beyond the earlier 132-entry prefix-based scan concern guarded queue fields or gradient/family flags.

All 2,669 direct putw calls are counted: 181 fixed within the requested header range, 154 fixed outside it and 2,334 unresolved by this deliberately local analysis. All 250 direct so_uput calls are separately marked Owner-relative. This is not an interprocedural address proof. It does not classify arbitrary computed offsets, every memory_fill/buffer.store destination, or every extension's wire arguments as safe.

The complete Owner u64 carrier is re-encoded and verified against the captured 436,880-byte Owner. Its original eight-table counts remain [0,1,0,0,0,1,0,0]. The original zero-resource gate remains failed and is not relaxed.

## Replay

Read review_entry.js in full and call:

`runRuntimeHeaderReviewEntry(IO,H)`

The entry re-runs the complete immutable-input review and requires byte equality with complete-finding.json. It returns the full finding. No program in this peer edits production HIA or changes a workflow.

The next qualification remains actual native reclaim, stale-token/reallocation and reset/query behavior on the final candidate, with all original resource-release checks retained.
