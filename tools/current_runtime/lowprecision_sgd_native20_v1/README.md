# Native low-precision SGD20: original execution and complete independent readback

This package preserves the first native execution of the fixed 20 Half/BFloat16 fixtures with all seven requested SGD states on source 502e99cd. The original execution **failed**. A later read-only audit establishes 19 complete cases and identifies one real remaining BFloat16 bit mismatch; it does not rewrite the original result or execute the image again.

## Exact execution identity and result

- Runtime: 15,869,326 bytes, SHA256 502e99cd1a3ae0675d701e2a5adf21e74aba6fd5ce69b6e5201c1307ed91da5b.
- Image: 16,777,216 bytes, SHA256 b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1.
- The preparation reread the complete 113-file source package, all 64 original compiler inputs and outputs, the complete ordered link request, both original tools and the successful original 65-process records. No object was reused. The 14 original caps and original native 600/120-second/4-GiB envelope remain unchanged.
- This package's only native SGD cohort used executor session 62243, worker CHECK_NATIVE_SGD20.v3.py and RUN_NATIVE_SGD20_ONCE.v3.py, with the fixed REQUEST.json under preparation-502-v1.
- Original outer terminal: exit 1; actual child CPU 35.841423 seconds; elapsed 38.250595049 seconds; both pipe EOFs and all owned-descendant cleanup verified.
- Original application limits: 90 CPU seconds, 120-second worker alarm, 150-second outer deadline, 2 GiB RLIMIT_AS and nice 19. These are not a cgroup or hard aggregate resource qualification.
- The original worker reports 20 cases, 139 recorded states and 11 cases passing all its original checks. Its FAIL status is retained verbatim.

The native request used four fresh parameter/gradient groups in each independent case session:

| Group | Original fixed Torch states |
|---|---|
| 0 | undefined-gradient, plain |
| 1 | momentum-first, momentum-continued |
| 2 | nesterov-first |
| 3 | decay-maximize-first, decay-maximize-continued |

All numerical work used the actual HIA image through the unchanged 14-file client. Python constructed literal storage bytes, sent public commands, decoded literal configuration words and compared observations. It did not implement SGD arithmetic or run Torch.

The fixed actual reference is the complete 1,396,372-byte Torch20 report, SHA256 7aa3c2caf8d010e6d2a8288f8f7811cd330cf2c2e78c187d793fd8af7f1b296a. It was produced previously with Torch 2.15.0+cpu, build d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2 and one intra/inter-op thread. The reference was not regenerated. The 60,041-byte case file is fixed at 6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d.

## Independent readback of the original run

READ_EXISTING_NATIVE20.v1.py imports the corrected reader in CHECK_NATIVE_SGD20.v4.py without calling its main function. It performs no native, model, VM, Torch or network execution.

Eight original failures occurred only during the final wire audit, after all seven numerical, layout, version and identity comparisons had completed. The fixed client deliberately probes a legacy operation and, on the specific status 7, retries through its documented rank-N operation:

| Exact original sequence | Observed instances |
|---|---:|
| legacy release 41(handle) returns an empty atomic status 7; immediately 147(1,5,same_handle) returns value 1 and no payload | 80 |
| legacy metadata 13(handle) returns an empty atomic status 7; immediately 147(1,2,same_handle) succeeds and its full rank-N/physical metadata is valid | 64 |

The new reader recognizes only these exact sequences. It requires the complete request and response schemas, every unused argument to remain zero, the same handle, the next successful record, complete metadata extents, initialized Storage bounds, dtype/width/incarnation/leaf/view obligations and the following physical dtype query. It does not treat arbitrary status 7, failed SGD, a wrong handle or a changed reply as success. The complete unchanged client method bodies and correspondence are preserved in ORIGINAL_CLIENT_FALLBACK_SOURCE_CORRESPONDENCE.json.

The read-only audit actually passed:

- 19 complete cases, 133 complete seven-state comparisons.
- An additional five complete states from case 19, for 138 matching states in total.
- All 14,725 captured request/response frames, including 14,088 frames from the 19 complete cases and the 637-frame original failed-case prefix.
- 114 actual version-5 SGD commands and 285 successful public-53 audits in the 19 complete cases.
- Five further version-5 commands and 13 successful public-53 audits in the failed-case prefix.
- Complete tensor dtype, rank, shape, strides, count, version, logical raw words, requires-grad, leaf status, storage byte extent, storage offset and underlying storage words.
- Parameter/gradient identity, momentum presence and continued-buffer identity, gradient object binding, exact exceptions and optimizer state keys.
- 55 updated-body invalid fallback fixtures.
- 4,857 independent audit assertions; CPU 2.020293020 seconds and wall 2.295006588 seconds in a separate read-only 30/60-second/1-GiB envelope.

The original failure records, original worker and original successful/failed per-case status strings are unchanged. The new audit is a separate result.

## Remaining actual numerical blocker

Case 19 is BFloat16, shape [2,33], parameter strides [33,1], gradient strides [0,1]. During decay-maximize-first, momentum logical element 64 and the corresponding storage word differ:

| Field | Actual HIA | Fixed Torch |
|---|---:|---:|
| momentum logical_bits[64] | 65535 / 0xffff | 32704 / 0x7fc0 |
| momentum storage_words[64] | 65535 / 0xffff | 32704 / 0x7fc0 |

Before the step, the parameter word at that logical position is 16256 / 0x3f80 and the gradient word is 32641 / 0x7f81. All other captured fields of that state compare equal. Both values are NaNs, but this contract compares the original raw bits; no NaN normalization or tolerance is applied.

The native version-5 command itself returned a successful semantic reply. The Python observer then detected the bit mismatch and aborted the session using the recorded failure cleanup. The seventh case-19 state, decay-maximize-continued, was **not executed**. It remains unqualified. The original 139 observations must not be described as 140 passing states.

The exact case-19 original result, bit-difference report, full original frames and complete terminal are included. Arithmetic repair is a separate source candidate and requires a new explicit image identity and validation. No repeat of session 62243 occurred.

## Controller provenance and bounded failure tests

The initial fixed root worker CHECK_PUBLIC_FIXTURES.py, its actual original 20-case/1,192-frame result, the original Torch-reference producer and original outer runner are retained. Complete forward and reverse source relations show the new controller's changes.

The first control test encountered a genuinely unavailable /proc/PID/task/PID/children interface. Its complete failure remains in controls-actual-v1. The corrected code reads the entire numeric /proc process inventory and joins complete stat records by parent PID and process start identity. A missing interface or malformed stat is never interpreted as an empty child set.

The final pre-execution control run passed 126 refusal fixtures and five actual bounded Python pipe probes: large dual streams, a nonzero process with preserved partial output, a child escaping into a new session, an absolute deadline and an observed CPU-bound refusal. These probes did not execute HIA or Torch. Linux subreaper enable/readback, adopted-child waits, full stream draining, exact wait status and disappearance of every tracked process identity were tested.

On a failed native case, the controller sends no release, retry or further public command. Normal finish_ok is set only after the original close, complete stream audit, process wait, process-group disappearance and child checks. The outer runner retains the original 150-second deadline and bounded five-second failure cleanup, and checks the same deadline again after its final report/input reread.

## Complete carriers and restoration

Two independently CRC/SHA256/Git/deflate-EOF-checked ZIP carriers preserve the original bytes:

| Carrier | Files | Expanded bytes | ZIP bytes | SHA256 |
|---|---:|---:|---:|---|
| run502-complete-carrier-v1 | 146 | 12,243,539 | 725,483 | d1825f3b69f38101a199bea491820e850bdfe294c4685bebfef7e62ce2c1a491 |
| controls-complete-carrier-v1 | 487 | 6,346,515 | 834,273 | 8ad59f0bd25b681c4320ff08a956db12775815ffba17716d9972605370ecffc3 |

The first contains every original SGD20 run file. The second contains the fixed client/reference, original parent fixture files, controller versions, initial failures, full control fixtures and complete read-only proofs as they existed when frozen. New carrier metadata does not inherit the original files' physical identity.

Both archives are completely represented by nine base64 transport parts with exact offsets, part pins and whole-archive pins. They are newly created evidence carriers, not pre-existing CI ZIPs. The native image belongs to the separate source502 build custody; this run carrier does not pretend to contain that executable.

To restore all 633 original files:

    python3 -I -S -B RESTORE_COMPLETE_EVIDENCE.v1.py --frozen <this-directory> --output <new-directory>

This entry actually restored all 18,590,054 bytes, checked every original body and compressed EOF, and reread every newly created file. Its successful restoration report is included. It executes no payload.

## Current and future entry points

- CHECK_NATIVE_SGD20.v3.py, PREPARE_NATIVE_SGD20_REQUEST.v3.py and RUN_NATIVE_SGD20_ONCE.v3.py identify the original executed run.
- CHECK_NATIVE_SGD20.v4.py contains the exact fallback reader repair. In this delivery it was used only by the independent read-only audit.
- PREPARE_NATIVE_SGD20_REQUEST.v4.py pins v4 for a future explicitly selected repaired source/image. It is supplied as executable preparation code and was not used to rerun the current image.
- Every preparation requires an explicit complete runtime SHA, all 113 source files, actual successful fresh64+link records and the new full image. It does not dispatch, retry or run the resulting request.
- No production default, registry, original HIA cap, main/ref or workflow trigger was modified by this subtask.

The finite results above do not establish full PyTorch compatibility, whole frontend coverage, unrestricted Owner correctness, cgroup qualification or numerical qualification for another image.
