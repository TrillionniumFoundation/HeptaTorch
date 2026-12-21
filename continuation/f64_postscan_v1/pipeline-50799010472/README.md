# Actual training3963 pipeline failure and bounded report transport repair

## Actual outcome

Run 50799010472, attempt 1, at 88c097302d19e732bf8ed74d58f12e344fd3a7d7 completed with failure. Its complete four-job page shows:

| Job | Job ID | Actual outcome |
| --- | --- | --- |
| SOURCE | 156768031267 | Success |
| Preserve complete SOURCE reports as immutable blobs | 156780105432 | Failure |
| Admit complete unified3963 SOURCE from this run | 156798044438 | Skipped, no steps |
| Native | 156798045034 | Skipped, no steps |

Both complete job logs and their original decoded SDK responses are retained. The SOURCE log records successful public SOURCE and native SOURCE preparation. The receipt job passed its original 188 offline controls and downloaded the exact SOURCE artifact before failing with `ReceiptError: WHOLE_FILE_LIMIT`. The terminal records zero journal events, no primary or last Git IO outcome, and no qualification or ref changes.

The failure is in the exporter's local original-file snapshot. The old complete read rejects a file extent above 16 MiB before export_snapshot can start its artifact/immutable-blob IO. The terminal does not record the member name or size; neither is inferred here. The original SOURCE artifact is 8,816,758 compressed bytes with 74 files according to the original upload log. Its uncompressed total has not been independently decoded in this review. The failure receipt artifact is 4,197 compressed bytes; the download tool returned an opaque file handle, which is not counted as member decoding.

`exact-original-terminal.json` is reconstructed from the one complete logged terminal according to the original finalize function: remove only the subsequently added local_terminal_file field, encode sorted ASCII JSON with two-space indentation and a final LF. Its 1,278 bytes, Git blob and SHA256 exactly match the terminal file identity recorded by the actual job. This is a complete identity-bound reconstruction from the actual log, not an assertion that the archive member was separately extracted.

## Eight-file source repair

Only the current training3963 receipt exporter, exporter controls, activation common/reader, report reader, activation entry, activation controls, activation contract and workflow change.

The new explicit report mode lets one original logical report use the remaining **existing 256 MiB whole-artifact budget**. Before each file read, the regular descriptor's extent must fit both its selected logical-file policy and the remaining whole-tree budget. Rechecks use the same mode and compare all original bytes and physical fields. Exporter main selects this mode only for the exact training3963joint workflow kind; the exporter rejects the mode for other kinds before Git IO.

Ordinary source files remain limited to 16 MiB. Prepared plans, manifests and semantic/official admission documents retain their original 16 MiB limits. Physical Git blobs remain at most 675,000 bytes, source chunks remain 491,520 bytes and HTTP replies remain at most 1,000,000 bytes. The whole artifact remains at most 256 MiB, with 2,048-file and 2,048-directory limits. This is a named transport-policy successor, not an assertion that the original per-report limit was unchanged.

The complete receipt reader, restore operation and SOURCE qualification read the same declared report policy. Admission takes an explicit report-mode snapshot. Consume applies one remaining total budget across its native and public SOURCE outputs. None of these changes creates or qualifies a native image. All original SOURCE predicates, three-field activation rules, native/ELF/stack/Owner/reference gates, HIA bytes and public mathematical populations remain unchanged.

The public contract's 56 file bindings and the fully reconstructed existing public derivation ledger do not contain any of these eight paths. They are retained unchanged. All changed active transport hashes close through activation/contract.json and 13 exact workflow SHA substitutions. The workflow retains 3 SOURCE, 43 native, 5 receipt and 5 admission steps in the same order. All 41 run scalars retain their lengths, with maximum 20,886 characters.

## Validation and remaining execution

The literal source derivation passed 210 checks, including complete before/after bodies and coordinate inverses for all eight files. A new independent read scope fetched 34 whole immutable inputs totaling 3,636,432 bytes, plus the two replay bootstrap objects. It passed 86 replay checks. The complete 723,198-byte generated return was captured before comparison and matched the original result byte for byte. The fresh complete replay result is retained as one 752,574-byte physical object.

The original 188-control program is retained with an additional finite report-budget function. The new exporter controls use the actual filesystem/export APIs on an explicit 16 MiB plus one-byte report, exact reconstruction, mutation and wrong-policy refusals, and a nine-byte aggregate-boundary model. The reader controls call the actual read_receipt/restore APIs through explicitly fake Git and reject changed report, tree and physical-blob policies. These CPython controls are generated and wired into the existing workflow; **they have not been executed here**. No Python, compiler, native executable or Torch was run during this source repair.

The old workflow failure remains terminal. No workflow was rerun and no ref was written by this agent. Root must review and publish the patch; a new ordinary CI execution must establish the new control results and every later qualification. This repair does not prove that the old complete uncompressed artifact fits its unchanged total budget or that any later native step will pass.

## Replay entry

Use repair-replayer.js factory `createSourceReportBudgetReplay(U)`; U.identity(raw) must return the complete keys in order `{blob_sha, bytes, sha256}`. Call `run(fixedInput, readSource, capture)`, with readSource receiving a full pin object and returning the complete text. Capture must retain the complete original-return event before equality. The factory's snapshot retains the complete failure if a replay or capture callback throws. All source arguments are immutable; the replay never calls the workflow or native code.

Full input pins, production paths, original evidence, complete derivation, fresh result and the finite active-path closure are listed in READY.json and complete-publication-body-roster.json. All newly stored evidence lives beneath this continuation directory. Original historical reports and failures are not replaced.
