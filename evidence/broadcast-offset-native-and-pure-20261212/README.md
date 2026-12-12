# Native HIA broadcast-offset execution and complete fixed-case readback

The unchanged broadcast-offset helper was compiled by the frozen HIA machine-code backend and executed on all 109,076 frozen model cases plus 49 protocol controls. The actual native gate and the separate strict pure reader each completed successfully. The reader binds every original ordered input case, each complete request and response, and every result line; it does not rerun native code or Torch.

The native run contains 214 batches and 109,125 frames. Among the original cases, 16,839 yield offsets and 92,237 reject unsupported or invalid semantics. Across originals and controls, 109,084 requests pass packet admission and 41 are protocol rejections. Protocol admission is distinct from a successful semantic offset.

The first cold build failed on duplicate SSA names. Its full sources, compile output and function-isolation diagnosis remain preserved. The corrected harness renames those bindings and adds source admission checks. The original weaker pure reader is retained as history; strict qualification applies only to replay_fixed_v3.py and its frozen inputs.

The archive preserves all 837 selected originals (58,377,336 bytes), including complete sources, exact old/new derivations, native requests and responses, model records, compiler/linker inputs, reports, actual durable job records and negative controls. The packager restored every selected original and compared bytes and POSIX modes, then rechecked all nine selected live directory censuses. Packaging did not execute native code or Torch. restore.py verifies the split archive and reconstructs originals beneath a new output directory.

This gate qualifies a standalone broadcast-offset helper and framed native harness. Integration with the real Tensor ABI, allocation/ownership, automatic differentiation, devices and full PyTorch semantics remains open. The canonical 800 gate and the 2,590 schema / 688 derivative / 17 system-contract target remain unchanged; this increment does not close those target-level obligations.

root-independent-review.json binds the complete source packet, actual terminal gates and three real GitHub blob responses. The repository coordinator separately checks every published Git object, full tree, diff and branch after the ref update. Uploaded blobs alone do not establish publication.
