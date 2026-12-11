# Targeted F32 gradients: intermediate routing and Saved-error state, caff1270

This publication contains the actual source changes from the published single-Owner ancestor 5bc91c0c through intermediate-target source 7de196e6 to source caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b (1270 HIA functions). It includes the complete caff aggregate. Included full before/after bodies and suffix inverses restore both entire ancestor aggregates, including bytes outside functions. The published restore_source_chain.py independently writes and verifies those complete sources plus the exact original owners/build support.

## Behavior and bounds

The first layer adds private propagation for one output and one or two requested F32 targets. A requested intermediate stops propagation below that edge unless another requested ancestor requires it. Saved validation and Saved release follow the nodes actually executed. Each result slot owns one reference, including duplicate handles. Existing public leaf and intermediate .grad state is preserved.

The second layer fixes the four observed Saved-error sequences. A single 96-byte command-142 request with retain_graph=False may preserve an executed prefix only after an actual Saved token was consumed, an original SavedVersion/SavedFreed error (6 or 10) was observed, result/context cleanup succeeded, and the original state_header guard passed. The entire owners wrapper is preserved by an explicit inverse except for this narrowly guarded step path. Its reply marker is cleared before every entry attempt, including allocation retries. Ordinary errors retain the original whole-Owner rollback and 32-byte error response.

This is a bounded implementation, not the full torch.autograd.grad API. The original 250 cases / 1000 rounds are unchanged. Exactly 600 rounds compare successful numerical results, metadata and aliases; 200 compare the original exception stage; the remaining 200 retained-intermediate rounds are explicit unsupported rejections. They are not counted as reference equivalence. Source bb89's separate retained extension is not part of this packet.

## Actual evidence on this exact source

- Source a0f3: all source/body/support inverses, original parser/SSA, 16-parameter limit and 25-unit partition passed.
- Compiler a134: all 25 physical units passed the fixed compiler, with the original 120-second unit and 3600-second outer limits.
- Boundary model a17f: all 106 HIA guard controls passed, including stale marks, small reply capacity, single/multiple/mixed requests, ordinary rollback, duplicate-result cleanup and the four original failing sequences. This model did not qualify OS allocation or transaction behavior.
- V10 a1b5: all original 250 cases / 1000 rounds passed the stated bounded comparison, with 8604 recorded model frames and four semantic-error commits. Original V9 failures at cases 49, 99, 149 and 249 remain preserved.
- Actual independent cold build a2fb: all 25 units were compiled afresh and linked with the fixed compiler/linker. None of the prior compiler objects was reused. The original limits and 16-GiB free-space admission were retained. The actual ELF SHA256 is 670de724394902849360f2c846db0d7196678aadf71a00605fdb98ca1f425472.
- Actual native replay a3f3: 250 native processes exited zero. All 8604 recorded model requests plus 4250 public initialization requests (12854 actual frames) matched the full expected response and before/committed Owner bytes. There were 406 ordinary error rollbacks and four Saved-error poststate commits. All 410 errors used the complete original 32-byte response contract. The replay ran neither Torch nor the HIA interpreter and performed no native process-memory writes.

Raw H terminal and complete stdout/stderr objects are included separately for every stage. The process exit zero of the old V9 census is not treated as a semantic pass: its aggregate explicitly contains four failures. The successful current source/model/native stages are bound to their own exact identities.

Only one actual cold build is claimed. There is no two-cold/whole800 qualification and no claim that another source's native result transfers here. The fixed reference fields is_view, base_is_none, is_leaf, storage_bytes and physical_hex remain explicitly outside the direct reference observation set. Whole native Owner equality is checked against the frozen actual-HIA model, independently of that public metadata scope.

## Included bytes and deferred large evidence

The packet includes all changed/added HIA bodies for both layers, all full original bodies and private-clone inverses, the complete caff aggregate, exact executed generators, independent owners/build files and complete support inverse, compiler/cold/model/native programs and observer inverses, the complete fixed 250-reference JSONL, all aggregate reports and actual H receipts, the independent scope review and its complete read receipts.

The selected-evidence CAS contains every original file from the four V9 failure directories, the complete 106-boundary directory and the complete Saved-error diagnosis directory. The packager physically restores those selected files and verifies their full bytes and original POSIX modes. restore_selected_evidence.py can repeat this restoration from the included CAS.

All 250 V10 case reports and 250 native case reports are rehashed and cross-checked, with a complete published census. The full per-frame directories for all 250 V10/native cases, the large native input map, compiler object files and the ELF bytes themselves are NOT included in this small increment. They remain at their original immutable host paths recorded in publication-scope-and-omissions.json and the original reports. A separate full raw archive is still required before claiming this packet is a complete offline evidence archive. A hash or host path is not described as an uploaded raw artifact.

The executed generators/controllers retain their original absolute paths and create-only output behavior. The source restoration utility is relocatable. No source, reference, model, compiler or native test was rerun to prepare this publication. Git tree, commit and ref updates are owned by the root agent.
