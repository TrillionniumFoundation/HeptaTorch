# Finite source support-binding audit

The report covers the nine already executed cases in the parent portable-forward source package. The independently instrumented replay reproduces every frozen evidence value: 27 original entry attempts, nine component attempts, 22 Owner phases, 94 complete state rows and 27 complete request/response frames. It observes zero calls to the twelve model-only external support functions. The 21 new functions also have a complete 368-function static call closure with no such support function.

The native compiler resolves nine exported support symbols from the complete, separately compiled original rng03 module. Its three remaining absent helpers are private. The hosted model adds twelve absent functions into one flat map and keeps same-name core definitions. Four such private helpers differ: core getw, putw, get4 and put4 call object_address, which remaps offsets with bit63 set; the private rng03 versions use physical offsets. This discrepancy is unexercised in the nine recorded source-model trajectories. This audit does not establish general equivalence, validate unexecuted F64/rank64 paths, or qualify the future public32 entry or a native ELF.

The three scripts below are complete audit-only sources. The report retains both exact source edits and full forward/global/coordinate inverse proofs. The original first-package files remain in the parent directory at commit 1206be3e7426460ef752786a4f38661229bbcffd; no second copy of that package is required in the repository.

## Replay inputs

1. Fetch every complete original2877 part listed in report.original_2877_parts, verify its full length and SHA256, concatenate without separators, and require the report.whole_original_2877 identity.
2. Parse all complete fn...end bodies from that entire source and all21 complete portable-forward-functions.hepta bodies from original_source_package.files. Preserve all original definitions; reject duplicate new names.
3. Parse complete_model_only_original_external_support_source from the whole frozen-source-inputs.json. Add only report.source_resolution.model_missing_functions names where absent. Require exactly2910 model definitions and preserve core-wins only for this hosted audit.
4. Supply immutable load/store adapters with identityCode=complete_identity_helper; rankn:initialFiles from the full original_source_package files; rankn:firstEvidence from its first-finite-evidence.json; rankn:modelDefinitions from step3; rankn:auditEngine and rankn:auditRunner from this packet.
5. Reconstruct every byte of complete-initial-owner.json, check its complete identity, and set rankn:initialHex to the entire hex representation.
6. Evaluate complete_case_replay_program and call it on indices0..8. Each invocation independently runs the complete source model, checks the whole initial Owner and every frozen evidence value, and returns all support/private-helper trace rows. No native, Python or Torch execution is implied.
7. Read the complete source edits and replay both inverse forms. All actual nine-case trace rows are empty; this establishes only unexercised support binding for these exact source-model trajectories.

The complete original source package is frozen as blob 180c6fd1a6bcb226c2f1b2e23f57078a6351f0f5 (2,203,888 bytes, SHA256 e5181628e812f928a6f4d51ad1b216fafcb1817f53ee09a6461f2a67db7a7dc0). The complete independent audit input capsule is c73b0930dd67237daf397dd971d14e3da8a9cacc (2,520,993 bytes, SHA256 68a070d526c78c472446d90c3579a2281ef6ba2cefea7c8206a8b82314a801fe). These are full-byte inputs, not alternative execution claims.

## Script interface

Evaluate `replay-support-trace.js` as an expression to obtain `replaySupportAuditCase(index, load, store)`. The adapters read and write plain strings or JSON values under the names in Replay inputs. The required `identityCode` is exactly `frozen-source-inputs.json.complete_identity_helper` from the original package. `rankn:auditEngine` and `rankn:auditRunner` are objects with `source` set to the complete two trace script strings. `rankn:firstEvidence` is the complete parsed first-finite-evidence.json array. All nine indices are 0 through 8 in their original evidence order. Empty `actual_support_and_memory_calls` arrays are the observed result, and every `whole_replayed_evidence_equal` flag must be true.

## Native build boundary

The report names the complete scoped_main_typed_triangle_cold_v1 source route that binds the original fbf4 source, 2,877 functions, 55 units and two independent cold builds. This audit has received its complete sources and contract; it has not received a successful original2877 build receipt or the corresponding ELF. A future public32 successor must bind its own entire source, counts and manifest through explicit complete source derivations while preserving the pinned compiler, standalone rng03/owners modules, image16 linker, original limits, exact argv, every input/output byte, ELF/stack predicates and complete process/physical custody. Native application and Torch qualification require their own actual evidence.
