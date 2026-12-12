# I64 nonzero159: exact HIA source and finite native qualification

This publication contains the exact 1,451-function HIA aggregate and all 162 producer qualification files. The aggregate SHA-256 is `8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d`; the producer source contract is `132f3ba491b868b7d1f5730dc299bd007127992eca98d52c15bd367ddc9e5929`.

## Implemented behavior and observed result

The I64 `nonzero` candidate emits the two-dimensional `[nnz, rank]` result for the fixed `as_tuple=False` corpus. The measured output stride is `[1, nnz]`, offset is zero and initial Version is zero. This qualification is bound to the original 6,756 fixed reference observations and the candidate's own machine-code image, SHA-256 `5fe7348be109c0f8c54cf5ae6449ec5b1a430211730cdfde4705e642f2dd148e`.

Actual native job `1a26c3b3cef-10ced-fdd7` succeeded with all 6,756 cases, 6,757 child processes and 59 separately checked protocol refusals, including eight late-failure transactions. The run verified 20,268 complete 17-field metadata snapshots, 27,104 response frames, 101,501 Owner observations and 33,800 CAS observations. Its complete record census contains 74,350 files. The original terminal and all three output pages were preserved: 40,398 stdout bytes, zero stderr bytes, complete durable EOF. The final emitted report exactly matches the complete physical report.

## Complete source and provenance

[The HIA aggregate](candidate-runtime.hepta) reproduces the exact source digest used by the independent native build. [All producer files](../../tools/current_runtime/rankn_i64_nonzero_qualification_v1/) contain the original reader, transport, Owner, CAS, rollback and negative-control logic with complete derivations. The [manifest](complete162-source-manifest.json) records every file's complete byte count, SHA-256, Git blob identity and original physical mode.

The actual source gate, `1a26c318fca-10ced-fd97`, passed its complete 162-file source checks. Packaging job `1a26c50c12f-10ced-fe8e` then preserved and restored all 11,184,624 source bytes and modes without executing product native code, reference code or source controls. Root review fetched every distinct actual Git object, reusing 135 previously verified identical files and fully reading the remaining 27. Both the 12,936,481-byte physical tree and 13,004,348-byte source bundle were reconstructed exactly from these bytes.

The complete SOURCE and native evidence capsules, exact original H records, physical report, package controller and complete source derivation are retained beside this document. The preceding publication's full verified ordinary Git receipt is also retained. This publication is followed by its own ordinary Git object readback before any subsequent ref update.

## Remaining qualification

Independent offline numerical replay is still pending. The finite native result does not establish the complete upstream `nonzero` API, other dtypes or devices, `as_tuple=True`, post-result mutation, OOM behavior or all PyTorch subsystems. Source adapters, the reference runner and cold-build provenance remain separately bound dependencies; this directory does not claim to contain their complete physical runtime records.

The frozen upstream scope remains 2,590 schemas, 688 derivatives and 17 systems; no complete item is credited by this finite qualification. The canonical default remains the 800-function source. The combined 1,457-function candidate requires its own parser, SSA, cold build and numerical validation.
