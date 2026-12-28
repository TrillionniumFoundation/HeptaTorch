# Exact7f855 public60018 bridge

This independent component connects the public low-rank F32/F64 cast command to the checked conversion kernel already present in the frozen7f855 source. It uses the published R51 HIA patch, complete command model and interpreter without changing their bytes.

## Recorded failure and product change

The original canonical344 classification records120 matched high-rank cases and224 low-rank failures at to() with NativeError status7. The original case36 frame17 contains opcode60018 in its112-byte request container and status7 in its48-byte response container. Both original containers, their ordinal16 pairing and the complete original classification are retained in evidence/. These observations precede this component.

Both frozen Tensor.to methods send tracked F32/F64 inputs through60018. The old rankn_to_copy_command calls rankn_to_copy_tensor directly. Its new, strictly guarded route accepts only source dtype0/4, rank<=4, requires_grad==1, enabled grad mode and target5..8 or13..17. It calls the existing cast_public_to_copy_r48_v1 with the original target and memory-format mode. Successful nonzero results are published before the original rankn_created_result cleanup. Failure or zero results never publish. The publisher's handle is not substituted for the original node.

Version, action, target, mode, reserved-word, strict handle lookup, error and response paths retain their original checks. Other inputs continue through the original rankn call.

Only rankn_to_copy_command changes in the aggregate runtime:3754 to6941 bytes, +4 blocks and+41 instructions. The complete714-byte rankn_mixed_compare_previous_command moves unchanged from scan23 to scan24. Its ABI and exported name are preserved. This leaves scan23 at256 signatures; scan24 changes92 to94. All28 clients and every other aggregate function remain unchanged. Root's separate low-F16 audit correction, the complex-view component and forwarding-capacity component are not included here.

## Runnable source interface

Use a complete frozen7f855 assembly with source82/, client14/ and canonical-client14/:

    python3 -I -S -B materialize.py --base-assembly /absolute/7f855/candidate --base-index /absolute/7f855/STATIC_SOURCE_INDEX.json --output /absolute/fresh/output

The declared source-stage budget is180 seconds and2147483648 bytes of actual cgroup MemoryMax. The caller must enforce and record that budget; the CLI does not replace it with an address-space limit.

The parent index must preserve every original field and all110 content identities. Only those110 physical path fields and the immediate parent_index.path locator may differ. The input index bytes are preserved in the full inverse and report. The original18797-byte builder is loaded from the supplied source82, with all64 units and all14 limits unchanged.

Outputs include candidate/{source82,client14,canonical-client14}, STATIC_SOURCE_INDEX.json, REPORT.json, HANDOFF.json, a complete110-file executable inverse, full ABI/provider/DAG proof, original native-SSA and declaration checks, the complete command-model transcript and a separate344-case command-selection projection. Exactly four source files change:aggregate runtime, manifest and the two declared owner files.

Each candidate file uses the unchanged original write/flush/fsync/full-readback routine. At most four independent files are written concurrently; all futures finish before the original source checker runs.

TRANSFORM.apply(source82_bytes, spec, adaptation, reverse=False) is also a component interface. It requires the complete frozen scan23/24 endpoints and unique entire command preimages. It does not overwrite a later whole runtime or silently accept a different owner. VERIFY.verify performs the independent full-source ABI, body, ownership and exact-count checks. Later composition must check explicit component intersections and rerun the original source gates.

## Actual bounded model

The new independent model job1a2bb3cdd3b-49c7-45d6 completed exit0 with complete1155-byte stdout and empty stderr, under declared180 seconds and actual memory.max2147483648. It ran the original80,232 wire/descriptor states,640 callee/address/lifetime states and22 mutation controls. Its80,894-row complete transcript is included as strict base64 of zlib bytes. Complete request, stdin, controller, launch, started, child, exit, witness, API and stream records retain their original text and integer nanoseconds.

The model executes the complete HIA command against bounded callee contracts. It does not execute conversion kernels, gradients or native Owner validation. Existing R51 native results are not transferred. The package's new source entry, compiler, linker and native behavior remain unqualified until their own actual execution.

## Read-only package audit

    python3 -I -S -B verify_package.py

An optional --output writes its report to a fresh path outside this package. The reader checks every manifest member, all complete original model records and streams, the entire decoded trace and its population, and the actual case36 request/response containers. It does not rerun the model, SOURCE, compiler, native code or Torch.

The original344 cases, reference observations, comparers and resource controls are unchanged. The fixed model and frozen inputs are reusable evidence of command selection and publication order, not evidence that224 new native cases have passed.
