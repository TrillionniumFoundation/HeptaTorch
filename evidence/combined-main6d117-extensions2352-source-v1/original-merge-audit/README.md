# Fixed main 6d117db + Saved/narrow/select v2: read-only integration proof

## Result and boundary

The original Python source composers rebuilt the fixed main endpoint as 2,313 complete HIA functions. The main aggregate is immutable Git blob 49030de85dd3831220a6e6bb1dd408f78176fc95, 7,203,447 bytes, SHA-256 42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450. This corresponds only to fixed commit 6d117db685b11021665edcd9c877fc85bae251b6. No later main state was substituted.

The final read-only checker actually exited 0. It read all five complete aggregates before and after its work, compared 2,275 shared ABIs, checked complete function extents/call edges/branch arities, and verified the exact three-block opcode wrappers. The static findings support a small future integration. No combined aggregate, new partition, compiler invocation, ELF, native case, Torch observation, or Git ref was produced here.

The proposed count 2,352 is the size of a checked function map, not an emitted or qualified product. Every future execution slot remains UNBOUND. Source-only composer/checker executions are not numerical qualification.

## Complete parent differences

| Endpoint, relative to the complete common weight-decay 2275 parent | Added functions | Changed old functions | Old complete bodies unchanged |
| --- | ---: | ---: | ---: |
| Fixed main 2313 | 38 | 8 | 2,267 |
| Own Saved/narrow 2303 | 28 | 4 | 2,271 |
| Select60003 v2, 2314 functions | 39 | 4 | 2,271 |

The main changes are command, tsgd229_update, tosgd_wd_gradient, tosgd_command, tosgd_state_inventory, tosgd_drop, tosgd_audit_entry and tosgd_publish. The extension changes are command, optimizer_audit, saved_release and so_audit_records. Thus command is the only old function changed independently on both lines. The 38 main additions and 39 extension additions have no name collision. Parameter types/order, returns and effects of every shared parent function agree; the complete original declaration lines are retained separately.

All five source bodies have the same nine external symbols. The old select v1 is preserved solely as a historical input. V2 changes only the complete rankn_select_backward60003_command body, 4,044 to 6,441 bytes; the other 2,313 bodies are byte-identical. Its valid-AD domain refusal and corrupt-descriptor error distinction are retained exactly.

## Minimum future source integration

Use the complete fixed main 2313 as the parent. Replace command, optimizer_audit, saved_release and so_audit_records with the complete v2 extension bodies. Add the 39 extension-only functions. Copy 38 of those bodies unchanged.

The one addition requiring adaptation is saved_adleaf60001_previous_command. Its old body is the complete 2275 command with only the declaration name changed. Its proposed body is the complete fixed-main 2313 command with the same single declaration rename. Both full bodies and the exact inverse are in conflicts-full-bodies.json.

This yields the verified outer route chain:

60003 -> 60002 -> 60001 -> 60012 -> 60010 -> 229 -> 227 -> 226 -> 225 -> rankn_expand225_previous_command

Every recognized wrapper forwards the same six arguments in order and preserves its entire fallback body. Copying the old Saved fallback without this rebase would bypass the current main's 60012 and 60010 routes. The complete state-dependent family dispatcher and its 220/221/217/2019 descendants are preserved unchanged. They are not inferred from a census of integer constants.

All seven non-command main changes remain exact. The proposed function map preserves 2,309 complete main bodies and 38 complete added extension bodies. The four replacement bodies and single fallback rebase are explicitly enumerated in merge-plan.json.

## Shared state, retention and release review

The complete Owner-related proof includes 68 named functions from the common parent, main and v2 extension, together with whole body identities and call edges.

| State | Relevant complete source | Static finding |
| --- | --- | --- |
| Descriptor total/private references, offsets 208/312 | saved_adleaf60001_private_retain/release; unchanged private Tensor helpers | Saved private hold changes both counters with existing bounded guards. No main layout change was found. |
| Scratch counter 336 | optimizer_audit; tosgd_audit_entry/reference; saved_adleaf60001_audit_private | Main's optimizer records are audited through the new current-main callee. Saved holds are then included before the original exact private-count comparison and scratch reset. |
| Saved Storage/Version ownership | so_audit_records; audit_hold; borrowed_row; saved_release and its complete old delegate | Borrowed records avoid double-counting node-owned Storage/Version. Original non-60001 release logic remains a complete delegated body. |
| Current captured optimizer empty key | tosgd_audit_entry/drop/publish; try_release_optional | The node=0/incarnation=0 sentinel is retained exactly. Parameter reference accounting remains; absent momentum is not treated as a live Tensor. |
| Gradient state | saved_adleaf60001_root/gradient_state; unchanged graph and gradient audits | Offsets 360/384/392 and the existing incarnation/layout checks are preserved. No new gradient-state encoding is proposed. |
| Family and kind selection | ua_family; rankn_expand225_previous_command; owned_optimizer_command; tosgd_command | Existing family routing and captured kind-3 mode-1 handling are preserved as full bodies. |

A valid Saved60001 root is F32 dtype 0, rank <= 4, with separately required requires_grad=1 at admission. The captured typed-optimizer node path requires rank > 4 and <= 64, dtype 5 or 6. These particular valid node domains are disjoint. This does not establish that all combinations of different nodes in one Owner have executed.

The three complete direct operation closures have 198 (Saved), 216 (narrow) and 219 (select) defined functions, no external symbols, and no dependency on the seven changed main non-command operation helpers. Each closure uses the intentionally transplanted saved_release; every other shared dependency is byte-identical to main. The global optimizer audit is examined separately because it must combine current main's captured-state accounting with Saved retention.

Future same-image checks still need mixed separate Saved and captured-optimizer nodes, canonical empty optimizer keys, both release orders, stale Version and rollback, all eight Owner tables, family 220/221 and kind-3 behavior, main 60010/60012, and all three extension interfaces. No old product result is transferred to these unexecuted combinations.

## Preserved checker failure and correction

The first audit checker required every shared direct-operation dependency to be byte-identical to main. It failed on the explicitly intended saved_release transplant. The full original checker, actual exit-1 SDK and exact three text edits are preserved.

The corrected checker requires that the shared difference set be exactly [saved_release], proves its complete prior-body delegation, and still requires every other shared dependency to be byte-identical. No HIA input, route plan, expected numerical result or original execution was changed. The next fresh read-only audit exited 0.

## Reproduction and recorded scope

The archive includes both checker versions, the exact correction, the original execution SDKs, all 25 small fixed-main source/registry inputs, the original 27-input manifest, four composer admission reports, the independent reconstruction source, and all eight final audit outputs. The five aggregate inputs are listed by immutable Git identity in result.json and are not redundantly copied into this audit archive.

Restore each aggregate to the exact relative path listed in result.json, then run:

python3 -I -S -B audit.py --root <restored audit root> --output <fresh absolute output>

The original input manifest is preserved with its creation-time state. Successful later composer execution is recorded in original-sdk-complete.json and main-reconstruction-report.json. Registry.json audits only its stated older 225–229 range; it is not claimed to allocate or exhaustively audit all later extensions. The actual full HIA route chain controls this proof.

Archive member timestamps/modes are deterministic transport metadata, not original host inode evidence. All files are read back byte-for-byte after archiving. Refer to the archive manifest for original file identities and the immutable master for actual-created blob identities.
