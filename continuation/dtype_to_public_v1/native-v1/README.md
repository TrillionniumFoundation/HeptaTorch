# Actual public dtype conversion gate

This independent finite gate exercises the published dtype-only methods against the existing HIA command 60018, version 1, action 1, preserve-layout mode 0. It changes no HIA numeric function and does not replace the canonical Bool clone workflow. The public client retains all fourteen modules from the fixed dtype SOURCE producer, including the existing Bool clone and complex/AD routes. Its prior 1,337 SOURCE observations and seven original plus ten dtype mutations remain prerequisites; this package does not promote those observations to native evidence.

## Finite public surface

The actual plans contain 42 complete source fixtures and four targets each: float32 (0), Bool (1), signed int64 (2), and float64 (4). The 168 plans use positional `.to(dtype)`, keyword `.to(dtype=dtype)`, and the existing new `.float()/.bool()/.long()/.double()` wrappers, with 56 plans per call form. Forty-two plans return the original Python/HIA tensor; 126 allocate an independent converted tensor.

Fixtures preserve complete physical bytes, logical bytes, sizes, strides, offsets and storage extents. They cover signed zeros, float subnormals, rounding boundaries, signed I64 extrema, every Bool byte, scalars, dense permutations, gaps, broadcasts, overlap, rank 5, rank 64 with large singleton strides, empty tensors and legal empty offsets beyond storage. NaN/infinity and out-of-I64-range vectors are retained in two additional source fixtures.

Exactly two float-to-I64 plans are outside the declared portable numeric domain. Their actual return status and all result bytes remain in the reference and native records. Unexpected errors still fail and preserve the primary exception; they are not relabeled as successful numeric equivalence. The other 166 plans compare all nine metadata/byte fields to the actual fixed Torch result. This is a finite pinned-build comparison, not a claim of full PyTorch coverage.

Kernel support for F16/BF16 remains unchanged and unexposed by this dtype-only frontend. This native gate adds no 16-bit or complex conversion qualification. Existing complex and AD public behavior is covered only by the retained SOURCE controls. Cross-dtype AD rejection remains unchanged.

## Reference execution

The reference producer derives from the complete fixed Bool private-cache collector. It preserves the original snapshot reader, private identity diagnostics, parent/private modules, all nineteen reference dependencies, BASE3 initial environment, five explicit import environment updates, eleven provenance checks and the single 600-second private-child deadline. The source-semantic target remains commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457; the actual wheel is separately bound to build d0f2af8b66b20da4baa50644c0cd3f887a2eae2e and version 2.15.0+cpu.

All 168 actual calls retain separate before/observed originals, 336 files in total, alongside the complete child report, custody, family report and stopped readback. The original sixteen-file preparation closure, including the dynamically loaded rankn_expand reference, must be retained by the caller. A successful installation or private boundary is not a numeric result.

Reference entry:

```
python3.12 -I -S -B reference_to.py source --repository ROOT --input ROOT/continuation/dtype_to_public_v1/native-v1/dtype-reference-input.json --input-sha256 f79de658d632a2fb85ed075648d94df6acaa6beb3f23ce0a267bbf757a6b3aa1
python3.12 -I -S -B reference_to.py run --repository ROOT --input ROOT/continuation/dtype_to_public_v1/native-v1/dtype-reference-input.json --input-sha256 f79de658d632a2fb85ed075648d94df6acaa6beb3f23ce0a267bbf757a6b3aa1 --reference-root PREPARED_PRIVATE_ROOT --output FRESH_REFERENCE
python3.12 -I -S -B reference_to.py read --repository ROOT --input ROOT/continuation/dtype_to_public_v1/native-v1/dtype-reference-input.json --input-sha256 f79de658d632a2fb85ed075648d94df6acaa6beb3f23ce0a267bbf757a6b3aa1 --output COMPLETE_REFERENCE
```

Use the complete repository path to the program. The parent selects and supervises its one child; callers must not invoke child mode as a substitute.

## Native execution and complete Owner evidence

The native worker requires explicit whole admissions for the canonical composed HIA source, the actual emitted dtype client14, the complete fixed reference directory and the cold-built binary. All twenty original cast, admission and layout functions are rechecked as unique complete bodies in the actual current source. No numeric Python fallback is used. Opcode147 creates the raw fixtures; those creations are expressly not claimed as public creation coverage.

The planned schedule is 925 application calls, 926 complete frames including initialization, and 1,851 complete Owner observations. These are declared counts until an actual execution and stopped replay consume every original. Converted results are released independently; each source is verified unchanged, and all tensor and geometry owners must be released.

Each `.to` invocation records the exact metadata147/version1/action2 frame, the separate physical-inspection96/query6 HTINSP01 frame, and, only for a different dtype, the exact conversion60018 frame. Every dispatch retains its complete packet, frame interval and before/after Owner pointer, length, live flag and raw identity. Observer memory reads issue no application command.

Same-dtype cases must return the identical Python object and HIA Tensor/Storage/Version, with all original bytes unchanged. The complete Owner is checked independently. If metadata queries change it, all 168 observations are retained and stopped replayed before this Owner gate fails. The diagnostic identifies each query boundary and explicitly records that no conversion kernel was dispatched. It does not attribute an observation-command mutation to an absent cast, borrow the old13/96q0/98 readonly qualification, or use the separate I64-only147 candidate as a four-dtype proof.

Seven-argument APIs:

```
run_public_dtype(A, custody, input_value, repository, modules, invocation, output)
read_public_dtype(A, custody, input_value, repository, modules, invocation, output)
```

The run API returns the complete stopped-readback object, whose `report.value` is the original report. The reader launches neither HIA nor Torch. It replays all real client calls through the complete retained wire/Owner originals and rejects any missing, inconsistent or altered carrier description.

Native SOURCE and actual modes:

```
python3.12 -I -S -B native_public_to.py source --repository ROOT --input ROOT/continuation/dtype_to_public_v1/native-v1/native-input.json --input-sha256 75161aa359bc209b9bd3b0e8a9320050a5058e832fbfbe0be8798ef97252a9d2
python3.12 -I -S -B native_public_to.py run --repository ROOT --input ROOT/continuation/dtype_to_public_v1/native-v1/native-input.json --input-sha256 75161aa359bc209b9bd3b0e8a9320050a5058e832fbfbe0be8798ef97252a9d2 --invocation INVOCATION --invocation-sha256 INVOCATION_SHA256 --output FRESH_NATIVE
python3.12 -I -S -B native_public_to.py read --repository ROOT --input ROOT/continuation/dtype_to_public_v1/native-v1/native-input.json --input-sha256 75161aa359bc209b9bd3b0e8a9320050a5058e832fbfbe0be8798ef97252a9d2 --invocation INVOCATION --invocation-sha256 INVOCATION_SHA256 --output COMPLETE_NATIVE
```

The invocation has exactly schema, binary, source_admission, client_admission and reference_directory. Its schema is `heptatorch.dtype-to.public.native-invocation.v1`. Source and client admissions have exact path/pin pairs; the binary has its absolute path and all three whole identities.

## Source controls and publication evidence

The native SOURCE mode reruns all 1,337 public controls and their original/new mutation checks, then exercises 24 exact encoder/parser controls (10 positive, 14 rejected) and three complete reused-Owner-carrier controls. Those format/carrier controls use synthetic inputs and do not claim native observations. The declared168/925/926/1851 schedule is separately recalculated from the fixed plans.

The derivation contains all 77 literal edits across the three complete programs, their complete forward and reverse identities, all reference input fields, five unchanged complete reference functions and the twenty original cast functions in the whole canonical aggregate. All 273 fixed runtime files (28,972,547 bytes) were whole read and all three identities matched in the hosted review.

This READY supplies executable reference/native entries; its separate actual-workflow successor is still being assembled. No CPython, Torch or HIA execution was performed by this hosted publication check. Existing 600/2040/330/120-second process and builder limits, 64-MiB whole-file/Owner bounds, 1-GiB cold-output limit and 2-MiB console budget are not relaxed.
