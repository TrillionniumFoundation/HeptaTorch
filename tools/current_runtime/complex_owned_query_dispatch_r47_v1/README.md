# Complex owned-query dispatch correction

This is a single-function source increment on the exact `0fd88734` parent. It adds the already-existing owned graph query mode `7` to `complex_command_refusal_v1`'s opcode `96` delegation rule.

The original fixed cases 486 and 504 fail on `96, handle, 7, 3` after the conversion has produced a public handle. Case 2833 fails on the same query after literal construction. Their complete original frames are included, including requests, responses and Owner archive pins. The Python finalizer attaches through this probe; the observable outer exception therefore appears in `.to()` or seed construction.

The old refusal function rejects C64/C128 mode 7 before `publicinspect_typed_dispatch_v1` can reach `native_f32_owned_graph_query_r46_v1`. The exact patch adds three pure instructions in one existing block. Function ABI, all 35 static calls, every branch target and argument, all other 34 blocks, and the full query function remain unchanged. The downstream query retains its mode, action, reserved-word, handle, type, Owner and lifetime checks. Constructors, conversion arithmetic and both clients are unchanged.

The included read-only Python control binds ten complete source bodies and the relevant methods of both original clients to the full fixed runtime. It replays the complete refusal body using explicit bounded external predicates, covers 9,000 unchanged opcode/mode states, 20 mode-7 delegation states, 137 original query request guards, all three captured failure frames, and three detected mutations. These are source/model results. No full source gate, compiler, cold build, Torch, or native workload was executed for this candidate. No new pass count is assigned to the original 318 or 3043 populations.

The intended native follow-up preserves all original cases, comparators and budgets. The 48 conversion case IDs remain in PATCH_SPEC.json. Only the three captured frames are claimed as direct wire evidence in this package.

Use TRANSFORM.py and INDEPENDENT_VERIFY.py through the exact entry contract. No file in the frozen parent was modified; no Git ref is changed by these files.
