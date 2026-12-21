# F32 Linear and CPU Generator on the exact 3924 image

This is a new, source-owned package at `tools/public_tensor_linear_main3908_v1`. It extends the published Module/Parameter implementation from `250cda96e3861cb7fedc30c9fd793936985b0528` and the independently composed optimizer image from `16dcd48c6f5a58fcfd2dc81f234ea73c3157be76`. It does not modify either parent namespace.

## Implemented behavior

`nn.Linear` creates native Parameters and applies the existing HIA public15 affine route for F32 CPU inputs of ranks 1 through 4. Weight reset precedes bias reset. The scalar gain, standard deviation and bound operations follow the complete pinned Torch source in order; Tensor arithmetic, random draws, stores and backward execution remain native. Bias omission, zero-sized dimensions, strided Parameter reset and constructor cleanup have explicit source-owned cases.

The CPU `Generator` belongs to the existing Runtime and Owner. Public60 through66 implement creation, seeding, seed query, full state read, state restoration, cloning and release. Public68 implements in-place uniform initialization. No second native process or Python random-number engine is introduced. The explicit Generator default seed is 67280421310721. Seed conversion accepts the existing signed/unsigned 64-bit range through `operator.index`. The byte-state API retains all 5056 native bytes and admits the native restore routine's canonical padding behavior.

`Tensor.uniform_` requires explicit `no_grad=True` for a destination requiring gradients. `nn.init.uniform_` and `nn.init.kaiming_uniform_` request that mode themselves. Successful native uniform fills advance the shared Version even for empty tensors; empty fills consume no random draws. Nonempty equal-bound fills consume the original per-element draws and preserve signed-zero behavior. Empty Kaiming initialization emits the exact intentional warning and skips the fill, Version increment and RNG advance.

A successful mutating frame followed by a bad reply or inconsistent readback poisons the Runtime and retains the original failure. An ordinary native refusal retains the original Owner transaction and exception behavior. Parameters, Storage, existing Module methods, state loading and old Tensor arithmetic remain bound to their complete parent bodies.

## Exact joint image and installation

The package binds the optimizer agent's full Runtime/admission source map. The HIA source is 12,901,676 bytes with SHA-256 `ee3eabee9e9c7007a8f4f56096313d70609cdcfa3d06ac33056fb881298d9293`: 3924 definitions, 64 objects, 43,728 call sites and 32,638 external calls. The original strict external-call bound remains 32,768, together with all original source, object, frame, stack, image and compiler limits.

All eleven unchanged SGD/AdamW implementation modules and the public optimizer import bridge are installed beside this Runtime. This makes the package's source binding explicit; it does not qualify an optimizer training run. The separate optimizer state/training collector must still admit its own complete execution, including its versioned packet format. The Module/Linear saved reader in this package covers the original HTORCH03 traffic of its 44 cases.

The checked-in runtime profile has `activation=null` and `native=null`. `install.py` requires the complete independently admitted 3924 low-level gate, the complete original four-file dtype installation and the unchanged original dtype qualification populations. It validates and copies all new package files before replacing the original package initializer. It records the complete initializer beforeimage and the new admission. No old 3919, Exp3908 or main-image result is transferred.

The installer and actual collector are implemented entrypoints for later authorized use. The `run.py` build argument must be the same complete gate root admitted by the installer. Its two native workers use the two cold images; the reference worker uses the fixed supervised private Torch interpreter. Neither entrypoint is invoked by the SOURCE workflow.

## Source and actual verification

The three-step workflow `.github/workflows/hia-main3908-linear-source.yml` checks out the repository with the existing immutable action pin, runs isolated CPython3.12 `-I -S -B` with exact contract and source-lock hashes, and always uploads the complete source output. The checker compiles all declared Python inputs, verifies the whole native source cut and exact before/after derivations, and runs only named NON_NATIVE models of the new adapter and saved-reader interfaces. The actual workflow result is pending until its complete reports are received.

The original 27 Module scenarios are preserved as complete source files. Seventeen new cases cover Generator seeds, cloning, full restore/canonicalization, F32 Linear ranks 1–4 and no bias, reset order, Sequential, empty input/output, strided reset, empty/equal-bound uniform, grad refusal and Saved-Version invalidation. Each actual case is written and wholly reread before advancing. The saved reader binds complete Tensor13/96/98 snapshots, full Generator63 states and both expected native refusal intervals to the original Owner request/response journals. Two native44 workers and one fixed-reference44 worker must satisfy all 88 exact comparisons and the original strict stderr/process/custody predicates.

The selected native evidence contains 42 complete function bodies from 23 complete original modules, including the existing strided RNG iteration helpers. It is not a substitute for full image admission. Ten complete pinned upstream files, including TensorIterator.cpp, are retained as source evidence. Scalar/source inspection does not claim numerical execution.

## Explicit boundaries

Only F32 Linear and the existing F32 uniform kernel are implemented here. Float64, Float16 and BFloat16 uniform and Linear require genuine typed native kernels; casting F32 draws does not close those tasks. The complete original Module restrictions remain explicit, including its current rank and copy/state-loading scope. The Generator exposes complete byte-state methods; it does not claim the separate PyTorch CPU ByteTensor state interface. `nn.init` is an exported module attribute, not a new package hierarchy.

Actual CPython source controls, native Linear/Generator behavior, fixed Torch comparison, same-Owner optimizer training and complete PyTorch coverage remain pending. Every earlier source draft and the typed-empty, bootstrap, source-profile shape and exception-persistence corrections are retained in the accompanying reports. None is presented as a newly observed native failure.

## Reproducible inputs

`contract.json` binds every installed module, all old/new scenario sources, the native source cut, the original dtype prerequisites and reference supervision. `source-lock.json` binds every new source body except itself and the workflow that supplies its hash. The complete production roster binds those two final files as well. Large original HIA plans are read only through their ordered immutable manifests; logical aggregate identities are not treated as readable Git objects.

Root remains the only branch publisher and actual invocation authority.
