# Native F32 multi-axis sum, R53

This extension routes tuple/list dimensions to the existing HIA sum constructor and backward graph. Python encodes dimensions; the native runtime calculates all tensor values and gradients.

The input is the unchanged R51 archive SHA256 9b19b91af4b4745c7fa5537d1cfebd5b4f15afc62d0ff6bc61bece3648cbf46a and index SHA256 04598cc6ccb905c4cfb2b6abbc9e6c6a42ff45668328366b32d2c7c6fae9036e.

## Native change

Only two of 4,455 functions change:

- softmin_protocol_previous_command adds selector 5461325 (SUM), mapping it to operation 7 of the existing validated reduction wrapper. MEAN remains operation 8.
- f32_multiaxis_reduce_nograd_r46_v1 preserves the operation through its validation blocks, then calls sd_sum_tensor and returns before mean scaling. Existing signed-dimension metadata, Owner validation and native sum autograd remain in use.

No function, import or export is added. The aggregate has 44,256 blocks and 210,762 instructions. Unit 22 has 256 signatures and 3,047 instructions; unit 27 has 256 signatures and 8,044 instructions. All fourteen original build limits remain unchanged.

## Reproduction

Use Python 3.12 or newer and fresh output directories. Run apply.py with --output /abs/sum-source for composition only. Supplying both --compiler and --linker additionally invokes the unchanged original 64 + 1 builder. Alternatively run the restored candidate/source82/tools/current_runtime/build.py directly with its --source-root, --manifest, --compiler, --linker and --output arguments.

A source-only composition or single-unit compiler pass does not establish a complete cold build. A qualified build record must contain all 64 compiler processes and one linker process, zero object reuse, clean EOFs, unchanged input hashes and the original limits.

Run tests/f32_multiaxis_sum_r53_v1/run.py against both complete candidate/client14 and candidate/canonical-client14 packages and the resulting native ELF. Preserve the identical 76-case plan against the original R51 clients and image.

## Scope

The client route is bounded to F32, rank 0 through 4, and at most 262,144 input elements. The finite suite is an independent analytic regression, not full PyTorch conformance or all-size numerical qualification.

The first executor became unavailable before candidate runtime validation. Recovery provenance is explicit: the applier reporting tail was regenerated from the visible implementation. Interrupted native attempts are not successful builds. Fresh build and test records provide their own evidence.

## Completed validation

Fresh builds on ai395 used the original compiler and linker, unchanged fourteen limits, and 64 compiler processes plus one linker for each image. No native objects were reused. The original R51 ELF remains 05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310. The candidate is 16,728,064 bytes, SHA256 59d5087240a69e38f74bd0a6db299345f92f2ea48608fe65fbfc1486279b8410, with 49,152 bytes of image headroom.

Both clients passed all 76 native cases: matching recorded 3,179 frames and canonical 2,370. The identical R51 plan passed only its four legacy/mean controls for each client; all 72 feature-related failures are preserved. Every run verified client and ELF identity before and after execution.

evidence/COLD_BUILDS.json.gz preserves exact original JSON text and hashes for the two complete 65-process records, entry reports, source indexes, driver and toolchain identities. evidence/VALIDATION.json provides the compact result. Recovery and prior interrupted attempts are explicitly recorded separately.

This closes the finite F32 tuple/list multi-axis sum gap covered by the plan. It does not declare the full PyTorch rewrite or broader runtime contracts complete.
