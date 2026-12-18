# Ordinary 57 F32 merged-leaf Version candidate

This is an isolated source candidate and a completed finite source-model regression. Public/native qualification remains **HOLD**.

## Concrete change

The complete `backward_command` body changes one call target from `ranknf32dag_extended` to `ranknf32dag_graph`. The original `ranknf32dag_extended` body stays byte-for-byte unchanged. The candidate preserves all 3,434 function names and their order, all original ABIs, and the other 3,433 complete bodies.

Parent: 11,274,792 bytes / `28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718`.
Candidate: 11,274,789 bytes / `d67b1010b771496827406ba44cb6521d95f712a911c916b9613de875b3c2bff8`.

The first source part is three bytes shorter. Parts 1–3 reuse the complete original parent blobs without any byte changes. Concatenate all four parts in ordinal order without separators.

## Evidence and cause

The original native3394 case 5, `f32-two-inner-nodes-share-required-leaf`, computes left=a@b, right=a@c, y=left@right. Its original actual Torch report expects Version 0 for a's gradient; the old native report records Version 1 at four observations spanning two held gradient objects. Those original failures remain unchanged.

Twelve complete functions on the old sequential double-backward/leaf accumulation/layout path are byte-identical between the historical3394 source and current3434. That old path commits each inner-node contribution to a leaf separately; the second contribution updates an already installed gradient and increments Version. Current3434's old `extended` selector returns 0 for previously accepted nodes, so it preserves that path.

The candidate selects the existing fully validated F32 DAG executor. That executor merges contributions in private dependency work slots before committing a leaf once, preserving the existing contribution ownership, fresh-sum/in-place decision and layout handling. It adds no Version reset and no case-specific runtime branch.

The complete pinned source-cause packet includes the old/current bodies and five complete fixed Torch source files. The original native Owner CAS bytes and an instruction-level native trace were not received; the historical tensor/query/Version records were received in full. The source path explanation and the new source-model regression do not establish the still-pending current native22 failure cause.

## Completed original case 5 source regression

The frozen original17 runner was adapted through 13 complete, reversible edits limited to source identity/count/schema and coverage. The fixture, numerical reference, public command sequence, capture, engine, Session, retry/instruction limits, and error expectations remain unchanged.

One candidate execution started from the original empty Owner with 64 slots and 131072 pool. It completed:

- 106 public commands and 107 original entry attempts, with one actual capacity retry.
- 54 complete states, including every cloned and failed trial state.
- 23 complete tensor observations.
- 14 public refusals, each preserving every committed Owner byte.
- Two backwards (retain 1 then retain 0), clearing bindings while holding original gradients, the original freed-Saved error 7, and all 13 public-reference releases.
- The complete original final-empty Owner observer.

The new source-model observations match all 322 original14-field values from the already received actual historical Torch case. Grad-function presence and the original CPU device condition also match. The four historical Version differences disappear in this finite source-model comparison.

Original VM coverage records entry into the DAG executor, fresh private summation and leaf commit, and no entry into the old double-pair backward body. The complete pure-data reader redecoded every state delta, entry/history/frame and complete tensor capture; its 500434 checks reproduced the same 322-field comparison. It did not rerun the VM.

## Scope of route selection

The preserved graph root requires op25, requires_grad 1, dtype 0, valid ordered parents and all node/shape/geometry/Saved/incoming-count checks. Ordinary leaves and non-F32 roots fall back. There is no new rank5-only restriction: the preserved basic gate accepts rank 1..64 subject to all its original conditions. Legacy inline workspaces at 160/168/184/256 and all other reserved fields retain their original zero requirements.

Previously supported single/double F32 graphs satisfying the complete graph gate now use the existing DAG. Its implicit/explicit seed, retain, Saved/Version, capacity and error gates are preserved, as are the original public entry transaction and budgets. Normal canonical, disjoint, stable Owner states are the reviewed scope; no new trap-cleanup or malformed-Owner guarantee is claimed.

The existing DAG work allocation is 56+40*(root+1). Allocation pattern/performance equivalence with the old recursive path is not claimed. No resource ceilings were raised.

## Reproduction interfaces

`buildOrdinary57MergedLeafCandidate(parent, draftRaw, identity, parserCode)` returns the complete candidate source plus the full composition proof. It requires the exact fixed parent and parser and checks global and positional source inverses.

`replayOrdinary57MergedLeafPublication(parentSource, executionInputRaw, actualReportRaw, dataReviewerCode, identity)` rebuilds the source/runner and replays only the complete recorded-data review. It checks the exact deterministic 322645-byte review result. It does not execute HIA, native code or Torch.

The execution driver and frozen input are retained for audit. The actual source run must not be silently repeated or relabeled. An initial, unexecuted data-reader decimal magic transcription was corrected to the exact original HTORSP03 literal before the sole data-reader execution; its full inverse and original text are preserved.

## Remaining work

The candidate is not yet combined with the separately published Bool3435 lineage or the retained3438+Owner work. Current all22 native/Torch revalidation and the relevant expanded single/double route boundaries remain pending. The original native17 case15 expected7/actual9 and all old failures remain unchanged. The successful finite case5 source result does not qualify the other21 cases or a new native image.
