# Explicit-seed retained MSE root before Saved error 6

This is an unintegrated, unqualified HIA candidate. It changes one function, saved6prefix_v1_prepare in main_callforward_3908_v1_57. It adds no function, changes no public ABI, and leaves owners.hepta and the complete original F32 block sequence unchanged.

Parent SOURCE publication: dc6b7908d7c5c3dcd552ddaa2bf1f96f26b4a25e. The later aa3d0da4ee541cca720f6b014d4f1a7073b7f656 public/workflow publication does not change that SOURCE. Do not treat any previous image qualification as qualification of this candidate.

## Selected request

The inline prefix calls the unchanged retainedfreed57_v1_request: exactly one valid opcode57 command in a 96-byte frame, reply capacity at least64, nonzero literal root and explicit seed, retain_graph0 or1, and zero reserved words.

It then requires canonical state, the original1..4096 slot audit bound, live kind63292 F64 MSE root, requires_grad1, root retain flag1, and no existing gradient binding. Seed validity, dtype4, and exact shape use the same helpers as mse_f64_v1_backward. The original full state audit must pass. The unchanged mse_f64_v1_check(root,live1) must return0 with state error exactly6.

Implicit seeds, previous root gradients, root checks returning any other status, and deeper-only Saved failures remain on the original path. No general hook semantics are claimed.

## Retention and ownership

Only the verified root Saved6 is cleared. The prefix captures the original allocation floor and calls f64binaryad_retain(root,seed). With no prior binding, the existing helper uses f64inplacead_gradient_copy(policy2): independent owned F64 descriptor, contiguous logical copy through tget/typed_store8, no reduction or host arithmetic. The original f64savedfix_accumulate_body → f64ad_assign → gradient_reference_retain assigns it.

The fresh descriptor's raw ownership marker is2 before command cleanup. The complete physical private-identity predicate rankn_previous_private_tensor has no +200<=1 restriction. The ordinary rank0..4 fallback reaches ua2019_private_tensor or typed_autograd217_previous_private_tensor through strided60015_previous_private_tensor; those wrappers add only the existing rank bound. No raw1 model is substituted for this real path.

On success the prefix calls finish_command(floor), then clears the stale state80 allocation alias. The original typed allocation transferred the storage/version and already dropped the temporary hold row; calling hold_release on that stale alias would be incorrect. finish_command normalizes new raw2 markers and performs the existing graph collection, which preserves the gradient reference.

The resulting gradient must be a distinct nonzero binding with exact shape and F64 dtype. The original MSE check must still return0/error6. After clearing that verified status, the unchanged full audit must pass. No MSE mark/run/deposit/apply, partial queue, parent VJP, leaf-gradient write, or Saved release is introduced.

## Existing Owner transition

owners.hepta remains e13e41741953fbf0e00f2c330bebcf660b8c57ed.

Its existing saved6_prepare block accepts only prefix return1 with error0. saved6_commit supplies error6 to semantic_header; a clean header reaches semantic_commit, which replies with6, drops the old state, and returns the trial. The retained gradient is therefore committed while the backward operation still refuses with its original Saved status.

Every selected copy, assignment, cleanup, recheck, or audit failure returns0 with its actual error. A missing error becomes corruption9 using the existing failed block. The existing Owner refusal path still handles allocation3 plus genuine capacity hints as a retry; all other failures drop the trial. No error-selector, retry, or rollback code is changed. None of this has been executed for the candidate.

## Fixed Torch source ordering

The complete files were read at pytorch/pytorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e:

- torch/csrc/autograd/variable.cpp, blob63e2ef57c05b19fd17479fe67abd36e49fc598e6: VariableHooks::retain_grad installs a retains-grad pre-hook. When dense grad is absent, the hook clones the incoming gradient with Contiguous memory format.
- torch/csrc/autograd/engine.cpp, blobeff32dd6bed45976e0a4d49c1769917e190dcb13: call_tensor_pre_hooks invokes retains_grad_hooks; call_function runs these before invoking the Node. evaluate_function calls release_variables only after call_function returns successfully.

This supports retaining the root seed before a root Saved exception. It is source evidence, not a newly executed Torch result.

## Exact integration

The component contains complete before/after bodies and one reversible prefix edit. Verify the full before body at unit57 offsets269020..271781. Replace only that body. Preserve every other complete body and the old export/ABI.

The six required existing external declarations are listed with physical providers in the component. Their types and effects are unchanged. Provider ordering is dependency-first: unit61 precedes MSE49, and MSE49 precedes unit57; do not infer order from the numeric suffix.

No new core or Owner-only definition is added: core count remains4005 if integration succeeds. This does not assert new import/call totals or packing admission. Rebuild the complete source main/probe graphs and check all fixed packing/compiler limits, the64-object limit, and the32768-external-call limit before generating a new SOURCE/native identity.

## Checks and pending acceptance

The unchanged bounded call/SSA reviewer was applied to this one complete body:223 checks,55 call lines,32 blocks, maximum5 block parameters, no duplicate SSA names, undefined local uses, argument/effect mismatch, or repeated mutable resource root. The four-callback reproduction returns the complete28,325-byte result exactly. It does not execute the compiler, allocator, Owner, Python, or Torch.

The actual acceptance gate is the independently isolated retained-root Saved diagnostic, rebound to the candidate image. It must preserve the opcode57/status6 failure and compare the retained root gradient against fixed private Torch. A remaining difference must stay SEMANTIC_DIFFERENCE_OBSERVED.

Before extending qualification beyond that diagnostic, exercise retain_graph0/1, selected mean/none/sum roots with explicit scalar and nonuniform seeds, zero-size output where admitted, and the rejection boundaries above. Existing61/19/135/126/21 populations remain unchanged. Prior-gradient, implicit-seed, and deeper-failure semantics remain out of this candidate's scope.
