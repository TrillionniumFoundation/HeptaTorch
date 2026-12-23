# Low-rank F64 inactive-view multiplication

This package contains two complete HIA function deltas, their exact inverse, and the independent native evidence for multiplication after an independent leaf view is rebased. The four affected F64 cases in the original low-rank reference population pass on the independent candidate. The full independent population remains **8/16**, with **16/16 lifetime and exact wire replay**. The other eight cases need the separately developed owning-view metadata changes. A cumulative image must be tested independently.

## Actual fault and implementation

The captured failing request uses the public Mul route with a kind 44, requires-grad view whose structural parent is a physical requires-grad-zero root. Its gradient edge at offset72 is zero. The original constant operand validator rejected the physical root once independently tracked views held it. Adding only the existing complete untracked-root validator admitted Mul, but the original DAG view step then sent a gradient into that physical root. The preserved first candidate therefore failed the mathematical oracle and final audit.

f64binary_broadcast_operand_v1 now tries the existing complete r45_f64_untracked_root_valid only after the previous constant validator refuses, then keeps the original owning-kind and <=256-element checks. No existing validator body is rewritten.

f64dag_step_v1 retains the view through the original path first. For edge72==0 it invokes the unchanged complete f64permview_valid_v1; only a valid inactive view finishes without allocating or routing a contribution to its structural parent. Every nonzero edge and invalid inactive view uses the complete original mapping path. Structural DAG collection, SavedVariable checks, active-edge VJP, release and owner validation remain unchanged. Both whole-function replacements are recorded in PATCH.json; reversing them restores every runtime byte of the pinned constructor baseline.

The independent cold build uses 43 units and 44 successful compiler/linker processes, the fixed tool binaries and all original 14 limits. It contains 4007 functions and 32602 external call sites. This is not the later cumulative 4026-function image.

## Preserved control failures and independent interpretation

The original local controls remain **23/26**, and the original full-backward preflight controls remain **10/12**. Their files and expected assertions are unchanged. CONTROL_INTERPRETATION.json records the following independent facts.

- Offset400 is a gradient-target hold count. Actual public leaf.grad=flat changes flat400 from0 to1 and back to0 on clearing the binding. It also changes refs208 from3 to4 and back while physical-view count600 remains3. Full native audits pass.
- Offset208 includes holds beyond physical views. Actual public leaf*flat changes208 from3 to4 and back on releasing the graph, while400 remains0 and600 remains3. Full native audits pass. A detached unmatched counter mutation is not thereby declared globally well-formed; the local validator was never an equality208==600 census for all graph roles.
- The alleged missing left Saved token was already zero in the captured owner. Writing zero changed no byte and produces exactly the valid selector result. Removing the actual right Saved token still fails with status7.
- A genuine SavedVersion mismatch fails with status6 before execution or gradient retention. The unchanged original function first records the failing Saved token at owner offset4016, then writes the status. The failed control incorrectly required all nonstatus bytes to remain unchanged. Original and candidate calls, results and complete owner bytes match.

The complete original backward_execute entry was interpreted against detached copies of the real captured owner, with no callee stub. Eight structurally invalid cases fail with7; a released graph fails with5; the changed version fails with6. Valid traversal stops at the original buffered-execute boundary. These controls are source execution on detached memory, not mutation of a live native process.

The two public ownership-role controls separately pass native lifetime and exact replay. Their additional read-only native recapture checks 84 request/response frames and 166 owner snapshots. The reusable, frozen control scripts and exact CLI are in controls/ and CONTROLS.json; they retain the recorded AI395 helper path.

## Evidence and limits

evidence/native-r2.tar.xz contains all original observations, requests/responses, replay traces, process records, local and top-level failed controls, interpreter traces, source contracts, native build records, source proofs and the independent product postcheck. INDEX.json indexes every payload by bytes, SHA256 and its observed nine physical fields. Every archive member was read back and checked. EXCLUDED_FILES.json identifies reconstructible HIA aggregates, unit copies, compiler objects, link streams and executables by their actual bytes/SHA; packaging deletes nothing.

The original failed candidate's generated object/link outputs and executable had already been retired by an external workspace operation. Its supplied historical marker is retained verbatim. The original build and test outcomes remain historical facts; this package does not pretend that retired files remained physically present. HISTORICAL_PRODUCTS_STATE.json records the current comparison with the earlier postcheck index.

The candidate, original observer, reference, original failed expectations and tool limits were not changed to obtain the interpretation. This closes the targeted low-rank inactive-gradient-edge behavior. It is not a full PyTorch qualification or a substitute for the cumulative native gates.
