# I64 floor_divide, remainder and fmod

This candidate extends protocol 150's current I64 default-layout tensor path. Actions 1/2/3 remain add/sub/mul; 4/5/6 are floor_divide/remainder/fmod. The 14-file public Python client is unchanged. This is an I64 tensor/tensor no-AD implementation, with a bounded native matrix; it is not full PyTorch coverage.

## Three complete HIA changes

- Unit08 rankn_i64_binary_combine: unsigned magnitudes, guarded unsigned division/remainder, signed floor and remainder adjustment. Original add/sub/mul blocks remain.
- Unit08 rankn_i64_default_fill: reject a zero divisor only when a new action reaches an actual output element. The original empty-output branch never enters fill.
- Unit13 rankn_i64_default_command: admit actions 1..6 with all other wire fields and guards unchanged.

The fixed PyTorch31a77 source explicitly returns INT64_MIN for floor_divide(INT64_MIN,-1), and 0 for remainder/fmod. All three integral CPU kernels check zero before arithmetic. Complete original BinaryOpsKernel.cpp and generic_math.h are bound. Source31a77 and actual wheel d0f2 remain separate identities.

The error path records native status7 instead of triggering HIA division. Owner rollback is an actual runtime requirement, not a conclusion from emit_response. The worker requires every refused transaction to preserve pointer, length, live flag and all Owner bytes, followed by a successful readonly packet that preserves the same complete Owner.

No function, ABI, import, export or callee edge is added. Total functions remain4211. The standalone change adds6 blocks,49 instructions and one existing terror external call site:22154 becomes22155. Unit08 retains255 signatures and unit13 retains152. All14 original compiler/linker/stack limits remain.

## Executable interfaces

apply_repair.py uses actual Python -I -S -B with --repository --input --input-sha256 --source --client --output. It reads the complete fixed source70/client14, runs the original builder source checks, applies/inverses the three whole bodies and both complete units, updates the complete manifest, removes prior image/object expectations and checks the entire candidate. It writes candidate/ and client14/ plus REPORT.json.

calculate(repository,I,parent_source,parent_client,custody) returns seven objects: contract,parent,client,changed,routes,old_summary,old_object_expectations. source_controls(builder,parsed,I,repository,custody) accepts the final composed runtime and requires the three exact complete bodies plus nine original boundary functions. The sibling bitwise functions are outside these guards; compose by complete function edits rather than requiring a standalone unit as the final unit.

native_worker.run_native(A,custody,I,repository,binary,expected_binary_pin,reference_path,reference_pin,output) is called after the common actual two-cold gate binds that binary to the full source. It consumes the complete independent divrem-reference.json with schema heptatorch.i64-divrem.actual-torch-reference.v1 and status PASS_FIXED_TORCH_I64_DIVREM_REFERENCE. Snapshot dtype is integer2; all9 shape/layout/byte fields and every original error message remain.

## Actual matrix, pending execution

cases.py declares50 physical cases and183 action observations:33 original operations and150 new ones. Ranks0,1,2,4,5,16,32,64 cover dense/gapped/permuted, broadcasting, zero stride, overlap, same handle and shared storage. Nine empty cases include physical zero or MIN/-1. Four zero-divisor cases include a late zero after an already-written prefix; two incompatible shapes are refused.

The worker uses actual Torch outputs, never the SOURCE model, for native comparison. It checks exact default layout/logical/physical bytes, complete input descriptor/Storage/Version/geometry preservation, independent output owners, stale handles, outputs surviving input release, output aliases surviving output release, final public/geometry release, original frames and Owner snapshots, and original normal EOF/exit.

## Evidence boundary and replay

Hosted review executes the actual pure HIA instruction text with JS BigInt over81 signed values:39123 mathematical comparisons plus243 internal zero guards. It checks complete function/unit inverses and local SSA/branch/call ABIs. It has not executed CPython, a compiler, Torch or native HIA.

The CPython SOURCE entry separately performs the same full scalar grid and three semantic mutants. Complete source70 apply, two actual cold builds, fixed Torch and native50/183 matrix remain pending. No actual failure may be replaced by model evidence.

Replay: Function(reviewer_code + "; return reviewI64DivRem")()(H,IO,inputPin). Compare the returned complete JSON with construction-finding.json. The author wrote immutable blobs only; root owns all refs and actual workflow execution.
