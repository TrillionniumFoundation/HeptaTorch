# R54: complete logical-not machine verification and public API regression

The new logical-not HIA image has passed the original complete 64-unit machine readback. The first public API run against that image reaches all 112 native sessions and exposes 18 complex-dtype failures: 94 cases pass. These outcomes are kept separate from full SOURCE admission and full PyTorch compatibility.

## Actual machine execution

- Fresh image: 16,773,120 bytes, SHA256 `58adc45296b425a4895d26431acb0c192ba417ab30a70fa1cbb25a7ee3a1d9d4`.
- Original 16 MiB image limit: 4,096 bytes remaining. All 14 original limits are unchanged.
- Actual job: `1a2c85d6857-49c7-268a2`, exit 0, no timeout, durable stdout/stderr EOF.
- All 110 source inputs, all 65 fresh build products, and all 64 object call matrices and frames were read. The complete proof is 4,170,701 bytes, SHA256 `242292c9f36dd7c817d2733353f5f75621d9bdc5429ed0d7c31ede8eae7991dd`.
- Defined machine functions: 4,498; imported records: 3,863. The root review checks these populations separately.
- Maximum complete stack path: 464,224 bytes; required stack including the original 4,096-byte reserve: 468,320 bytes. Sum of complete frames: 9,072,736 bytes. The original inspector includes 16 bytes of call-frame overhead for each defined function.

The raw installation job, all 12 installed controls, full runtime report, full decoded proof, and actual job records are retained. This readback does not run numerical application cases.

## Public default-output logical_not

The proposed Python frontend exposes Tensor.logical_not() and logical_not(input, out=None) through the HIA command 60026. The numerical operation remains in HIA. All 14 client files are retained; three files change with complete forward and inverse patches.

The 112-case population covers 12 dtypes, scalar values, ordinary and transposed layouts, ranks 5 and 64, empty tensors, and four requires-grad cases. Each case exercises the method and top-level function, Boolean output values and metadata, a second logical negation, unchanged input bytes, release, and native process termination.

The original v1 attempt failed in the probe's file audit before spawning any native child. Its complete actual failure remains present. The v2 repair allows only an anonymous write pipe during native-session construction; regular files, read endpoints, standard output descriptors, closed descriptors and use outside construction remain rejected. Seven real descriptor controls pass, and all cases, client patches, numerical expectations and resource limits remain identical.

Actual v2 job `1a2c85f04b8-49c7-268f3` executes 112 native sessions: **94 pass, 18 fail**. Every failure is complex64 or complex128: the input is created successfully, then the native logical_not command returns status 7. All nine shapes/layout cases for each complex dtype remain in the regression. The complete actual report, trace inventory and failure projection are retained.

Non-None out, in-place APIs, the original copy-gradient 112 population, original731, full SOURCE admission, and full API compatibility remain unqualified. The complex native operation is the next numerical repair; the source-recovery and seven-function copy-gradient work continues independently.
