# Float32 last-axis LogSoftmax: SLEEF positive logarithm

This layer fixes the six remaining non-NaN discrepancies in the frozen 345-frame LogSoftmax matrix after the last-axis reduction fix. It adds one HIA helper and changes only the two LogSoftmax last-axis logarithm call targets. The complete source grows from 1,235 to 1,236 functions; 1,233 original functions remain byte-for-byte unchanged.

Parent source SHA256: `5e83785215e51c75a44b20941acd4c4903513cca2bcbeaa2d61e5622df067ea2`.
Candidate source SHA256: `50b085028e6877705089bb4a8fcb8f76bd174fb7d4efbf1689cd5cde1bffb50b`.

## Implementation

`native_logsoftmax_log_positive` implements the positive-normal SLEEF `xlogf_u1` arithmetic path for finite Float32 words greater than or equal to 1.0, using existing HIA integer word arithmetic and the existing `fmaf`. Other words use the unchanged inherited `logf`. The restricted domain is appropriate for the finite sum of exponentials after subtraction of a finite maximum: the maximum contributes 1.0.

Global arithmetic, Softmax, non-last-axis branches, all backward functions, and unrelated source bodies are unchanged. The project verifies exact construction and complete recovery of its parent. The original preparation-time contract is retained; executed qualification is recorded separately in `evidence/`.

## Actual reference path

The fixed reference is PyTorch 2.15.0+cpu at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2, one thread. Its `libtorch_cpu.so` SHA256 is `afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170`.

The retained actual machine code for `at::native::AVX2::serial_vec_log_softmax_lastdim_range<float>` calls `Sleef_logf8_u10@plt` at 0x7261786, 0x72617b9, and 0x726191c. Its complete 2,427 function bytes and disassembly are bound in `evidence/actual-target/`. The pinned `vec256_float.h` also calls `Sleef_logf8_u10`.

An initial diagnostic against public `torch.log` failed: 41 of 5,504 candidate words differed. Its failed process, assertion, full input/output streams, and original qualifier are preserved. Public `torch.log` uses the unary VML path; this build has MKL, and pinned VML source provides the MKL `Ln` specialization. This is a different oracle from the actual LogSoftmax SLEEF call.

A minimal C ABI transport then called both `Sleef_logf8_u10` and `Sleef_logf8_u10avx2` from that exact library. It only loads/stores vectors and invokes the supplied function pointer, with no logarithm implementation. Both symbols produced identical words on every input. Exactly the same 41 words differed from public `torch.log`. HIA source did not change between the diagnostic and direct-SLEEF qualification. The qualifier derivation keeps the all-words-exact predicate and adds library/symbol identity checks.

Primary source pins and attribution are in `official-sources.json`, `evidence/reference-profile.json`, `NOTICE`, and `LICENSE-SLEEF.txt`.

## Executed results

| Actual execution | Parent | Candidate | Scope |
| --- | ---: | ---: | --- |
| Direct fixed-library SLEEF positive-word matrix | 5,468 / 5,504 | 5,504 / 5,504 | 5,489 distinct inputs plus 15 vector-padding entries |
| Production LogSoftmax forward matrix | 129 / 345 | 135 / 345 | Direct group, forward without grad, forward with grad entry routes |
| Previously exact finite regression subset | 45 / 45 | 45 / 45 | All three entry routes |

The raw matrix includes integers 1 through 257, exponent-field boundaries and neighbors around the SLEEF normalization threshold, and 4,096 deterministic random mantissas. This is a tested matrix, not an exhaustive proof.

Forward execution uses real descriptors, storage access, `tget`, and `soft_index` on the middle row of a 3-by-N tensor. Six finite discrepancies at width seven are fixed; all 210 inherited NaN bit discrepancies remain at this layer. Outer rows, frame boundaries, and input immutability were checked.

Candidate raw helper ELF SHA256: `9339f3f35cd2e8686bceebf13bccd1d24cd3e465b81c21b63ae6e16246d7e768`. Production-forward ELF SHA256: `f4f67f7d8a6922181a73ed0cdf5e34eedc61421da9099cc025188c68bfdb2a5d`. HIA runs as native machine code; Python and the C transport are qualification infrastructure.

## Recovery and limits

`recovery/restore.py --output ABSENT_DIRECTORY` checks the pinned manifest, compressed bytes, expanded tar, exact member population, hashes and modes, then restores into a new directory. It does not execute recovered programs. The capsule retains complete source inputs, successful and failed native artifacts, actual reference frames, process streams, callsite bytes, and compiler/linker and qualification dependencies.

Regenerating references requires the pinned Python 3.12 and Torch installation with its custody manifest; the full installation is not embedded. Scripts retain their recorded absolute workspace layout. Restoring evidence alone does not qualify relocated execution or the full runtime.

This layer does not qualify full autograd, accumulation, owner protocol, the complete runtime, a cold self-hosting build, or full PyTorch API compatibility. Whole-source 800-function inverse validation and integrated execution must be rerun on the subsequently composed source. Internal function counts are not PyTorch API-completion counts.
