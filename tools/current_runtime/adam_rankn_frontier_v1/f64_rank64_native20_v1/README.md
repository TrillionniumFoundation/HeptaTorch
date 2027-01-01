# F64 rank5–64 Adam and AdamW: actual native20 / 180 stages

The one new application run, session **45596**, passed all **20 cases / 180 stages**, with **60 native Adam updates**, **180 successful public opcode53 observations**, and **15,027 complete request/response frames**. The complete worker report and real process terminal are retained unchanged.

The candidate is root's v2 source `8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd` and image `663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057` (16,445,440 bytes). The full 113-file source package, all 64 object files and all 65 recorded build processes were read before the application run. This task does not compile or link another image.

## Client and controls

The private client is derived from the already tested inline F64 client that retains duplicate-SGD semantics. Two literal edits update the documented dtype/rank scope and remove the old F64-only rank>4 rejection. The existing common rank>64 bound remains. All other 13 client files, optimizer arithmetic, AdamW dispatch, checkpoint methods and state identity behavior remain byte-identical. The complete before/after client and full control inverse are retained.

The generic native24 worker's numerical, lifecycle, stream and termination functions are unchanged. Its explicit bindings and finite population are changed to the fixed high-rank20 source/reference. Every non-main original function was checked byte-for-byte before execution. The same complete pipe supervisor and helper source are copied unchanged.

The 20 F64 cases comprise seven rank5, six rank17 and seven rank64 cases, including Adam, AdamW, AMSGrad, ordinary strided and broadcast-gradient layouts, and empty tensors. Their nine stages are initial, step1, step2, zero_false, zero_true, no_gradient_step, new_gradient, loaded_checkpoint and step3_after_load. Full tensor metadata, raw logical/storage bits, versions, optimizer state, checkpoint aliases and the previous optimizer's state after the restored step are compared with the exact fixed reference.

## Actual limits and outcome

The original limits remain 90 CPU seconds, 120 seconds worker alarm, 150 seconds outer deadline, 2 GiB address-space cap and nice19. Observed total child CPU was **54.492594 seconds**; wall time was **63.56845917800092 seconds**, including final control readback by **63.62704891100293 seconds**. Exit0, both real EOFs, child reap, process-group removal, all owned process identities gone and zero retries were recorded. This is a local bounded application result; no aggregate-cgroup qualification is inferred.

The original reference is root's already completed session88788. All 2,230,675 reference-report bytes and all exact uint64-valued input bytes were copied verbatim and pinned. No Torch or sourceVM process was rerun. The cdc93 intermediate image and earlier native24/native28 identities were not executed again.

## Complete custody

`actual-capture-v1/result/INDEX.json` binds all **206 members / 19,063,165 decoded bytes**, including the client, controls, fixed reference, all original application logs, individual case reports and full raw request/response streams. Three ordered base64 files reconstruct the **1,258,374-byte ZIP**, SHA256 `5f675dded30f414a2e5dbfd47986b612db061e436a9ca6a0add370db60fcf78f`.

The capture read every member to CRC/EOF and independently recomputed SHA256 and Git blob SHA. It replayed the complete original raw-wire reader for each case and exactly matched each recorded wire result, then re-read the full 337-input closure with its actual physical identities. The capture itself passed with 2.280673 total CPU seconds / 2.3446318849964882 seconds wall under the original 30/45/60-second, 256 MiB custody limits.

The initial capture draft used the wrong nesting for the existing amsgrad configuration key. This was found by source inspection before execution. Both complete drafts and the one-edit inverse are preserved; only v2 was executed. No completed application was repeated.

## Scope

This records the exact ordinary public API population above. It adds no registry entry and claims no universal Adam/PyTorch or full-Owner qualification. No damaged Owner inputs or malformed wire tests were created. Root owns publication and the separate source/build/machine evidence. The next offline130 integration uses a new release identity and its own installed smoke/SGD48 results.
