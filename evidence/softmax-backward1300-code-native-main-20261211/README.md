# Exact Softmax / Softmin backward: 1300-function HIA code and original main results

This increment publishes the complete HIA source, each complete source derivation, and the actual original main-native reports for source `f72d34c17c40737d243a61c7165932598bb04ca00e6f370461ef3f86790bbad9`. It is a code-and-results increment. The separately prepared complete physical archive is not included or claimed to be downloadable in this commit.

## Result and implementation

The original fixed 1,576-case main loop passed on this source's own image `bff495287eb438477296b6610995678ba260779ed0f70e90c6531d4da3a042da`: 2,592 backward calls, 136 refusal checks, 99 native processes, 64,374 physical frames including 198 initialization frames, 30,831 complete Owners, 242,188 value words, 12,928 capability and physical-read checks, and 5,888 audit checks. Actual job `1a2671a90c6-10ced-ad54` exited 0 with 6,987 complete stdout bytes and no stderr; both streams are durable and complete. Numerical execution took 172.429613 seconds.

The code makes F32 backward addition, multiplication, reduction order and fused multiply-add operand selection agree with the fixed AVX2 single-thread reference. It includes the complete vector, multiplication-order, serial-tail and nonlast-axis derivations. The final nonlast change affects the nonlast Softmax accumulation and adds one private FMA helper; all other 1,298 bodies are unchanged from its 1,299-function parent. The original fused arithmetic implementation and the original gate, session, reference inputs and numerical assertions remain pinned.

## Preserved failures and physical evidence

The vector and multiplication-order candidates' original failures at case 171, and the serial candidate's original failure at case 428, remain in the actual reports with their full authoritative terminal/output receipts. Those outcomes are not relabeled as passing.

Every included file has been checked against its complete physical bytes and the original prepared packet. The object/image, native physical-validation and original-input reports are included as records. The much larger original frame, Owner, four-image and object archive remains an explicitly external dependency for now. Its independently restored local archive contains 49,909 files / 661,646,025 bytes; its identity is recorded in `external-archive.json`. The source and reports in this increment can be reviewed without that archive; full physical restoration additionally requires those external bytes.

## Scope

This result covers the complete original main loop for this exact source and image. It does not claim the separate 40 Saved-alias cases, 110 lifecycle cases, independent numerical pure replay, a new full800 source admission, two independent cold builds, resource gates, or qualification of the later retainTrue composition. Canonical default source and full-contract closure counts remain unchanged. Internal function count is not a PyTorch API completion count. The overall PyTorch rewrite remains incomplete.

Production source: `tools/current_runtime/softmax_backward_exact1300_v1/`.
Actual reports and complete publication input identities are under this evidence directory.
