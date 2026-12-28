# Complete public 60018 command model

`MODEL.py` executes the complete original and candidate `rankn_to_copy_command`
functions through their return, using the pinned `FROZEN_VM.py` interpreter and
explicit callee contracts. The candidate is 6,941 bytes with SHA-256
`8d7a34c4ee55630b632db58555544e7b7f287a43a330428506a093e522042ef0`.
The enclosing dispatcher has already selected opcode 60018. The wire record is
eight little-endian u64 words: opcode, version, action, handle, target, mode,
reserved0 and reserved1.

The retained run passed 80,232 bounded wire/descriptor states and 640 callee
return/address/lifetime contracts. The 360 newly selected dispatch states are
active F32/F64 sources of rank 0 through 4, targets 5–8 or 13–17, modes 0–3 and
grad mode zero. All other original routing and ordered effectful calls remain
unchanged after projecting away the declared metadata reads; the selected route
substitutes the backend and adds only the explicitly checked publication calls.
Malformed commands and failed lookups have identical complete before/after
call traces. Metadata reads occur only after successful strict lookup.

Successful nonzero new results call `publish_tensor` before
`rankn_created_result`. Zero results and error states never publish. The original
node, rather than the publisher's return value, reaches `rankn_created_result`.
All 22 negative controls were detected, including omitted publication,
publication after finish, error/zero publication, changed old callee arguments,
premature metadata access, and each widened dispatch or wire-validation guard.

`validation/complete-command-model/REPORT.json` records the inputs, full-function
exact inverse, unchanged relocation body and separate recipe-fragment inverse.
`MODEL.jsonl.zlib` retains every complete before/after call trace and all control
results: 80,894 rows, 61,726,686 uncompressed bytes. All compressed bytes were
decompressed and checked against the original byte count and SHA-256.

Run independently from the repository root:

```sh
python3 -I -S -B tools/current_runtime/real_cast_public_command_r51_v1/MODEL.py \
  --output /tmp/public-command-model-fresh
```

The final `SOURCE.py` also pins and executes this complete model. Its fresh v5
run from the `complex-source-v2` parent passed in 53.44 seconds under an actual
180-second wall limit and 2 GiB address-space limit, with exit zero and empty
stderr. The integrated transcript is byte-identical to the retained standalone
transcript. Every one of the 82 source files and 28 client files in the v5
candidate is byte-identical to the v4 candidate. The source gate unconditionally
preserves both complete client trees; the inherited client-edit branch has been
removed.

This is bounded dispatch and publication-order validation. Callees are stubs;
the model does not execute conversion kernels, real error mutations, tensor
lifetime, native ownership or the compiler. It does not qualify the original
224 observations or a full PyTorch rewrite. The relocation test uses recipe
fragments and does not replace `SOURCE.py`'s full 110-file inverse. Source counts
and SSA checks alone do not establish instruction legality. This model executes
the actual final IR operations; the separate real cold build supplies compiler
evidence.
