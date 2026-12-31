# Exact diagnosis of the original Scalar + bulk fresh65 link rejection

The single original fresh65 diagnostic completed 64 object compilations and then the unchanged linker exited 2 with empty stdout/stderr and both EOFs. It did not time out and produced no native image. No original native source was rerun during this recovery and diagnosis.

## Proven refusal

All 64 actual failed-build object bodies were recovered from already frozen parent archives. Their ordered request is exactly 20,766,708 bytes with SHA-256 `5a9f1d03e634f5db70d34151084a85a2009ca775d6225d4e4f3a36555d30bf46`, identical to the original failed link input.

The complete original 44-function HIA linker source and unchanged bounded VM reach `f1/b68` while allocating the 64th object's `.text` section. Original text is 16,778,261 bytes, inter-object alignment is 435 bytes, and the 4,096-byte header produces code end 16,782,792. Page-rounded extent is 16,785,408, exceeding the unchanged 16,777,216-byte limit by 8,192 bytes; the unrounded excess is 5,576 bytes.

A separate source-model run without a cut completed in 1,177,707 steps and returned 4,294,967,295. Every recorded call, load, and store equals the complete earlier cut trace; the full 16 MiB output and 32 MiB work buffers also match. This is source-model evidence tied to the exact native request, not a native instruction trace.

## Complete evidence

`SUMMARY_REPORT.json` separates original native observations, exact content recovery, original-source interpretation, and remaining qualification. `ALL99_FIXED_INPUTS.json` lists every whole parent transport body and source-capsule input. All 99 were read completely from Git and checked again after materialization. The recovered report lists all 64 object identities. The model report lists every original ELF section and allocation, and the gzip contains the entire ordered call/load/store trace.

`original-fresh65/` retains the actual original preparation, controls, failure report, and worker streams. The original 328-file physical capture was packed before an executor reset but none of its transport parts had been uploaded. `OFFLINE_BOUNDARY_V1.json` preserves that gap. Exact restored object content does not recreate old device/inode/timestamp state, and this delivery does not claim that old capture was recovered. The recovery reads every u8 and Owner container payload; only the three needed Scalar payloads are decoded from the fully hashed 207-member Scalar ZIP. The other 204 Scalar payloads are not claimed as redecoded here.

The 5,838-byte executed full-return controller includes one terminal LF added during materialization relative to its 5,837-byte prepared form. Both exact files and the byte relation are retained; the original HIA source, parser, and VM are unchanged.

## Portable recovery

Use a checkout containing the fixed paths in `ALL99_FIXED_INPUTS.json`, plus this directory. The following controllers accept explicit paths and create fresh output directories:

1. `RECOVER_EXACT_REQUEST.py --repo REPOSITORY_ROOT --lock RECOVERY_INPUTS.json --failed-build ORIGINAL_FAILED_BUILD.json --output NEW_RECOVERY_DIRECTORY` restores the exact 64 bodies and original request under the unchanged 90 CPU / 120 wall / 1 GiB diagnostic limits.
2. `DIAGNOSE_EXACT_REQUEST.py --request NEW_RECOVERY_DIRECTORY/link.request.bin --build ORIGINAL_FAILED_BUILD.json --source original-candidate-linker.hepta --source-parser image16_source.py --model CHECK_COMPLETE_ORIGINAL_HEADER.py --output NEW_CUT_DIRECTORY` runs only the unchanged source model, with its original 2,000,000-step cap.
3. `CHECK_FULL_REFUSAL_RETURN.actual.py --request NEW_RECOVERY_DIRECTORY/link.request.bin --source original-candidate-linker.hepta --source-parser image16_source.py --model CHECK_COMPLETE_ORIGINAL_HEADER.py --cut-report SOURCE_MODEL_REPORT.json --cut-trace COMPLETE_SOURCE_MODEL_TRACE.json.gz --output NEW_FULL_RETURN_DIRECTORY` completes the unchanged source model and checks the retained whole trace and buffers.
4. `RESTORE_SOURCE.py --capsule REPOSITORY_ROOT/tools/current_runtime/current110_scalar_result_physical_u8_bulk_io_v1/source-capsule --output NEW_SOURCE_DIRECTORY` restores all 112 logical source files and reruns the original source checker. The active builder is `package/tools/current_runtime/build.py`; the source82 builder is a distinct separately pinned body.

These are recovery/diagnostic commands, not native qualification or new CI dispatches. The recorded executions are already complete and need not be repeated to reuse their results.

## Limits and publication

All original 14 source/object/image/stack limits remain exact. The failed local run did not verify an aggregate cgroup, so no formal fresh65, machine64, original3043, Scalar, or full-SOURCE qualification is assigned. The independent bulk-only CI run 53010261956 remains separately identified; observation 006 records it as queued.

All components are immutable Git blobs. The binary trace has been read back completely as base64 through unreferenced commit `c9ecad5a4b4e14e6bcc7f5a413e193723d042adf`, path `COMPLETE_SOURCE_MODEL_TRACE.json.gz`. Publication must anchor the raw binary blob, not substitute a reference-only description. No branch/ref was updated by this agent.
