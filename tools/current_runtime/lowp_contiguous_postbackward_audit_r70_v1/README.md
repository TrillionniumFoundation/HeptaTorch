# Post-backward Half/BFloat16 audit: one-body source repair and dc48 composition

This source delivery preserves the original contiguous32 failures and their lawful native captures. It changes only halfclone2806_global_dtype_audit, first on4a70 as edfffb25 and then on the independent dc48 source as d29aab03. The dc48 backward_command and three F64-seed helpers, and the earlier four contiguous graph/backward bodies, remain byte-identical. It does not change the client, tests, oracle, wire format or public ABI.

## Observed defect and repair

The exact legal140-frame capture contains a low-precision leaf1 with graph88=1, held600=1 and total208=2. Backward installs its gradient8 in descriptor384 and generation392. The original global audit's b19 selected error9 solely because that gradient pointer was nonzero after u1542_rankn_adview_admit had admitted the leaf. This is separate from the earlier pre-backward clone/view repair.

The new path is limited to the existing nonzero-gradient branch with clean status, rank<=4, dtype5/6, requires_grad1, kind0 and root664=0. It keeps the original halfclone binding validator, equal leaf/gradient dtype, and requires the complete normalization-cast graph validator to return1 for both the leaf and its gradient. The original zero-gradient success path and all other original blocks are preserved. The graph validators retain original geometry, UID, version, reference census and binding obligations. Rejection returns to the original error path; global held-counter comparison and cleanup remain.

PATCH.json includes the complete11882-byte before body,16012-byte after body and exact reversible changes:7 appended blocks and48 operations. There are no additional functions. This is not an unconditional removal of the nonzero-gradient rejection.

## Separate source identities

edfffb25:16424047 runtime bytes;4723 functions/45772 blocks/217453 instructions/64units. Construction1442 and independent original source gate145f passed.

d29aab03:16432593 runtime bytes;4726 functions/45798 blocks/217561 instructions/64units,27960 imported call instructions. Construction14b3 passed under60CPU/90wall/2GiB. Independent original source gate14cb passed under10CPU/15wall/256MiB (CPU0.405704185/wall0.406570979); independent census14d7 passed under the same original small gate. Of113 source files,109 remain unchanged; runtime,unit11,unit manifest andPROFILE are updated. Of all original bodies,4725 remain unchanged;63 units remain unchanged. ENTRY changes only its fixed PROFILE identity.

The complete source proof carrier holds both entire1,184,454-byte and1,329,708-byte source relations in11 fixed base64 transport pieces. These are exact compressed transports, not excerpts. Independent replay1571 decoded both complete streams through zlib EOF, checked hashes, all113 old/new members, whole runtime and unit inverses, complete metadata/PROFILE/ENTRY relations and the eight explicitly protected bodies. It compared the full reconstructed changed outputs with the actual candidate files. Replay used10CPU/15wall/256MiB, exit0 and dualEOF; CPU1.023629481/wall1.024442229. The parent package files named in each full113 index remain required for reconstruction of unchanged files.

## Lawful read-only diagnostic, with its limit

Candidate diagnostic1477 used the immutable original captured Owner without writes. It completed3,083,986 source-VM steps and stopped at the first original putw in to_view_audit. Complete-stream reader149a inspected207,497 trace events and105 direct global calls: the new path observed binding_valid(leaf1)=1 and graph(leaf1)=graph(gradient8)=1, with no global error9 selection or terror before that write guard.

This is a bounded diagnostic observation. It is not a successful complete global audit, public53, native application, full Owner proof, or arbitrary-state first-trap proof. The original read-only guard deliberately refused the cleanup write. The original first trace reader148c exited-9 with empty output and noREPORT; its signal origin remains UNKNOWN. ReaderV2 only replaces repeated prefix splitting with a linear complete-chunk split and preserves all original checks and10/15/256 limits. It rereads the existing trace, not the model.

## Original evidence and transport

The legal140 capture and original31-file diagnostic core were already delivered under ledger2f1cfc0c5f514354cccb15a3d841e551a44a55c2. Root published that core and the original complete global source context. This delivery adds exact source contexts, controls, all actual raw start/status/stream receipts, both source proof carriers and the independent replay. The earlier88-file4a source ledger remains ba6a2287374bcf45fbc0e9beb22c9f58218b44db.

All physical or uint64 observations are preserved in original raw JSON bytes. Ledger summaries contain only safe scalar values and whole-file references. A stalled direct large-proof read was terminated as a transport cell; it was replaced by fixed complete transport pages. No original execution was repeated because of that transport event.

Large original trace gzip streams remain immutable on ai395 and are bound in the complete raw diagnostic reports; their separate full Git binary carriers are still pending. This core does not claim those pending binary streams are already installed.

## Application status

Root separately executed the new d29 native65 and MACHINE gates. The contiguous32 control ledger is04c11de830d170b3679a27ebf5f053204e1b34a9; it fixes the original32/96 plan, reference and client with seven identity-only worker edits. Root's new contiguous32 job15ef still reported26/32 and96 observed stages; it is retained as a new failure, not upgraded by source or diagnostic success. The next task is the subsequent real post-backward audit rejection. No native process was launched by this source delivery.
