# Saved AD leaf 228: independent official 20-lifetime reference

This is a reference-only successor of the raw SavedOriginal220 collector. The 14,316-byte fixed plan is exactly the plan already used by the new wire228 native20 run: five Float32 rank0–4 geometries, two save phases, and two release orders. It does not replace the noAD16 or detached36 contracts.

## What is observed

Each case enables a real leaf, saves it through the official C++ SavedVariable path, accesses the saved Tensor without detach, runs real leaf backward, observes the current .grad, accumulates again, clears .grad while the previous public gradient remains live, and rebuilds a fresh gradient. It toggles current requires_grad, mutates under no_grad, records four stale-Version accesses with original exception text, releases stale Saved holders, resaves the current Version, exercises a second interval without a public leaf handle, and finishes both release orders.

The common public timeline has 670 planned checkpoints and 2,670 complete 17-field snapshots over the 20 cases. The existing completed native20 records were read, not re-executed, to verify every checkpoint label, public-role population and all 5,165 directed relationship keys. These are planned reference denominators, not claims that Torch has run. Gradient-binding, backward-call, holder-edge and Saved-access observations are preserved additionally; they are not silently added to the public snapshot denominator.

## Saved-only ownership is isolated

The earlier noAD collector used MulBackward's saved operand. An AD leaf used directly as a differentiable input would also be retained through a gradient edge. This successor therefore uses a small official torch.autograd.Function holder. Its only Tensor argument is an independent scalar trigger. The leaf is supplied inside a non-Tensor tuple and saved by ctx.save_for_backward. The holder's backward is never called; all numerical differentiation calls Tensor.backward on the actual leaf.

At every save the observer records and checks actual needs_input_grad and every next_functions entry, proving that the only input edge retains the trigger and not the saved leaf. The observer does not store the tuple or the leaf on ctx. It explicitly requests the non-clearing saved_tensors getter, and accesses owner.saved_tensors directly. The raw SavedVariable, TensorImpl, Storage and Python identity facts remain unmodified.

The pinned d0f2af8b66b20da4baa50644c0cd3f887a2eae2e sources provide the causal chain: PythonFunction unpack_input collects graph edges only for direct Tensor arguments; _save_variables constructs real SavedVariable entries; saved_tensors invokes SavedVariable::unpack; a no-hook leaf uses saved_original_=true and returns the retained data_ after the Version check. The worker records the actual wheel git_version and the reader binds it to that fixed commit. This does not claim hook, nonleaf, view or forward-AD reconstruction.

Weak references to every public Tensor role and every holder graph node are recorded throughout. Final raw Storage expiry and all weak observations are retained. The summary fails if any final Tensor or holder is still live or the original Storage is not expired. It never substitutes a desired lifetime result.

## Existing execution boundaries are retained

The same official Torch/NumPy requirements, complete private interpreter copy, fixed wheel and 12,567-member verifier, exclusive strict-oracle lock, and four original 900-second process supervisors are retained. Host Python runs the coordinator and reader without site imports; the isolated private Python executes Torch. Every case error, complete process stream, source inventory and original observation line is retained. Both full and compact archives use the actual --root/--include interface; immutable action revisions and finalized artifact IDs/digests are unchanged.

The workflow uses the current closure branch, its own path and the exact 20 input paths. It neither compiles nor executes HIA. The candidate source is read only as a full-byte identity at tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta. No local ELF qualification is transferred to a future formal run.

## Validation and identity stages

The local source checker actually parsed all 14 Python input files, checked all nine shell run bodies, verified all 20 complete input identities, replayed complete before/after text derivations, and matched the original native20 public timeline. It imported only source helpers, not Torch, and executed no candidate.

Source identities flow from the fixed plan and observer to worker/collector, then to the reader and workflow. The workflow is outside its own input hash table. Review/manifests are external to the five-file producer census. There is no self-SHA cycle.

Official execution, reference output identities and cross-implementation strict comparison remain UNBOUND. Once actual records exist, all 17 fields and all four directed relationship values must compare without normalization. Raw numerical TensorImpl/Python addresses are meaningful only within each run; the comparable contract is identity preservation and pair relationships. Original native acquisition accounting, all eight Owner tables, the 620 native controls, and the two preserved harness failures remain separate original evidence.

