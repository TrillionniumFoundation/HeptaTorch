# Prepared lowprecision Adam HIA candidate

This additive package contains actual HIA source for Half/BFloat16 Adam/AdamW state, admission, and arithmetic. It is a prepared candidate, not an executed or qualified implementation.

## Fixed basis and scope

The parent is the exact 8b83 complete 113-file package: runtime 15,869,210 bytes / 8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd; PROFILE 129,472 bytes / 6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b. Original F32/F64 rank-0..64 branches and public ABI headers are retained. The new proposed domain is dtype 5 or 6 at rank 0..4. Higher-rank Half/BFloat16 remains outside this candidate.

The change replaces ten complete Adam bodies and adds twenty-two complete HIA functions. The expected aggregate is 4,562 definitions, 44,584 blocks, 210,715 instructions, and the same 64 units. Shared RMSprop implementations, global dtype predicates, and shared Owner counts are unchanged. State step remains F32; moments must match the parameter dtype. Two-byte typed loads and stores are used for Half/BFloat16 numerical data. Configuration fields remain their original 64-bit representation.

The three complete proposed units stay under the original caps. Unit26 has 213 declarations, 117 definitions, 2,253 blocks and 6,556 instructions. Unit16 has 213 declarations, 115 definitions, 982 blocks and 3,975 instructions. The integration unit has 249 declarations, 146 definitions, 723 blocks and 3,359 instructions. No cap has been increased.

## Source ownership correction

The earlier prepared-units-v1 files passed only the limited function type checker. They contain a known circular module dependency: integration calls two new unit26 helpers while unit26 calls original integration providers. This was found before any original source gate or native invocation. Those files are retained as an unactivated historical candidate.

In prepared-source-v2, three complete original Adam wrappers (owned_adam_initialize, owned_amsgrad_initialize4 and adam_scalar66_element) are relocated from integration to unit26. Their prepared-v1 bodies and ABI headers are unchanged by the relocation. The complete original integration source has no internal call to any of these three wrappers. Unit26 replaces their external declarations with definitions; integration removes their exports and definitions. All other original provider locations remain unchanged. Full original 64-unit DAG validation is still required.

## Actual checks completed in V8

prepared-static-v3 contains the complete checker, fixed function/signature input reference, seventeen source-only refusal fixtures and the actual result. It checked all thirty-two added or changed complete bodies with 24,921 assertions: fixed ABI types, exact decimal integer bounds using BigInt, all call signatures, per-block scope, global SSA identity, branch and edge argument types, terminal placement, original per-function caps and complete block reachability. The seventeen text mutations were refused. No Owner memory or wire data was mutated or executed.

Complete forward and reverse edits for all three units were executed in V8 and reproduced their fixed whole input bodies byte for byte. These results are not Python AST, original HIA compiler, original source VM or native execution results.

## Portable source-only entry

The unexecuted Python entry is prepared-source-v2/PREPARE_COMPLETE113.py:

    python3 PREPARE_COMPLETE113.py --package ABSOLUTE_8B83_PACKAGE --frozen ABSOLUTE_FROZEN_DIRECTORY --output NEW_ABSOLUTE_DIRECTORY

The frozen directory must contain the exact PATCH.json, ORIGINAL_SOURCE_VM.py and PREPARE_METADATA_CACHE.v2.py from this delivery. The original 18,797-byte builder is read and hash-checked from the parent package. The entry preserves the original 60 CPU / 90 wall / 2 GiB / nice19 source component budget. It reads the complete 113 inputs with stable file identities, invokes the unchanged original source gate on parent and candidate, invokes the original SSA checker without running the VM, verifies every original function and all 64 units, checks all fourteen original caps and acyclic module imports, writes complete source/profile inverses, and rereads every original input and candidate output.

Expected candidate output is OUTPUT/package. Python syntax, this whole-source entry, and all native stages have not executed while the executor is offline. No success report is fabricated.

## Isolated client

prepared-client-v1/client/heptatorch contains all fourteen complete files. Only optim.py changes, by five exact edits, from the c6e client with duplicate-parameter SGD and F64 high-rank Adam. It permits dtype 5/6 only at ranks 0..4. All numerical operations still go through HIA; the client adds no arithmetic implementation. The complete optim forward/reverse relation is included. CLIENT14_MANIFEST.v2.json is the complete current fourteen-file manifest including the new optim Git identity. The earlier shorter manifest is retained as preparation history. This client has not been used with any image and is not installed as a default.

## Open numerical obligations

The arithmetic kernel narrows moments and denominator intermediates after each corresponding Tensor operation. Scalar coefficients for multiply, divide, lerp and addcmul/addcdiv use the fixed upstream float/opmath behavior. The original F32 step and original version-update code remain in place.

This is not yet a numerical proof. Non-dense intermediate gradient and denominator materialization can change vector-loop geometry; the current draft still has an explicit verification gap there. Fixed scalar/vector FMA, NaN payload and tail behavior also require lawful actual comparison. The three original source units and the newly recovered full unit24 are provided for completing that work. Do not treat the V8 type check as approval of these numerical details.

The original Torch reference session23068 remains FAIL with exit -9 and no final REPORT. Its twelve original case files and 108 recorded stages remain partial observations from that failed execution. The old fce3 lawful public12 run observed constructor refusal; it never executed lowprecision Adam. Neither is upgraded by this prepared package. A new complete reference must have its own execution identity, exact wheel/dependencies, full site audit and original resource gates.

No new local process, Git ref update, production default change, scheduling task, native qualification, aggregate cgroup grant, full SOURCE grant or Core grant is issued by this delivery.
