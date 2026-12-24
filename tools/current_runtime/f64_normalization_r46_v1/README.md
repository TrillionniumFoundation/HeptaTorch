# Float64 normalization, native HIA (R46)

This package adds Float64 Softmax, LogSoftmax, Softmin and the existing Softmax2d module dispatch to the published normalization/Complex/F64 parent. Forward and backward arithmetic executes in native HIA. The Python change dispatches the existing API to the matching Float64 native operation.

The frozen image is 41d3ce9eeab2d438134a138813349cb1465422b776cfb2f5a6de735b4ede314b (16,007,168 bytes): 4,195 functions in 49 units, 67 complete source files, 14 active client modules and 21,866 ELF external-call relocations. All original 14 compilation limits are unchanged. Every cold build starts 49 compilers and one linker; no cached object is accepted.

## Scope and recorded results

The fixed Float64 matrix contains 494 original normalization cases and 228 width/axis cases. All 722 match the frozen actual Torch reference under the original exact-bit, metadata, warning and error rules, including all 694 native Owner audits and complete fresh wire replays. The reference uses Torch 2.15.0+cpu, commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, default AVX512 dispatch and one thread. Neither CPU profile nor tolerance is changed to obtain a pass.

Separate same-image compatibility groups cover original F32 normalization494, F32221+112, Complex2/35/56, training8 and composition52. These retain the original workers, case values and comparison rules. F32333 uses its original opcode57 client and original avx2 reference profile. Some groups overlap; their counts are not a unique coverage total.

Saved24 remains 12/24, not qualified on this exact image. Six output-mutation cases differ in the version-error message; six output-alias cases reject alias creation with native status5. All24 Owner audits and complete replays pass. reports/Saved24.known-failure.json preserves the failure. A correction requires a separate source successor and qualification.

The implemented domain is the fixed same-dtype Float64 rank0 through rank4 contract, including strided, overlapping and empty inputs and the tested IEEE cases. This does not establish every Float64 shape, cast or autograd topology. The long original35 suite qualification is separate. Production registry: 0/2590 native registrations, 0/688 derivative registrations and 0/17 subsystem completions. Full PyTorch rewrite completion is false.

## Reproduction

Use Python with assertions enabled and -I -B -S. Supply the repository containing the published namespace tools/current_runtime/normalization_complex_union_r46_v1 and its dependencies. Exact parent files are pinned in CONTRACT.json; the parent commit is 013c6c153c13857398ed7e3e0ac7b8f2a15514b9.

1. Run reconstruct.py with --repository, --output and --inputs-sha256, using the digest of this package's final INPUTS.json.
2. Run build.py with --source pointing to the reconstructed candidate directory, --client14, --compiler, --linker, --output and --inputs-sha256. Compiler and linker must match CONTRACT.json.
3. Run run_f64.py, run_normalization.py and run_f32.py with --source-directory, --native, --torch-python, --torch-package, --output and --inputs-sha256.
4. run_core.py additionally takes --python and --torch-source for the original Complex/training controls.

Each output directory must be fresh and outside the input tree. Reconstruction actually executes the published parent entry, applies the byte-pinned generators, checks all12 whole old-function changes and24 new helpers, and computes the complete64 parent-source and14 client inverse. Three owner relocations preserve original function bodies byte for byte. The final qualification/evidence manifests index actual public source/cold/runtime receipts and all preserved failures.

## Numerical mechanism and provenance

The kernels preserve the reference double-precision eight-lane reduction order, scalar/vector tail choices and fused multiply-add behavior. LogSoftmax uses vector logarithm for partial tails and fused backward subtraction. The preceding20 finite mismatches, earlier admission failures and initial compiler failure remain in the evidence record.

Primary sources and licenses are in primary/. SLEEF provenance is commit5a1d179df9cf652951b59010a2d2075372d67f68 under its included Boost license. Torch sources and headers use the included Torch license. Offline comparison/diagnostic programs may use Python arithmetic; the tensor runtime does not use it as a fallback.
