# Actual BF16 layout and AVX2 boundary diagnostics

These are two completed, independent reference-only executions on the existing fixed CPU PyTorch wheel. Both original H supervisor jobs succeeded with exit code 0, complete durable output, no timeout, and both streams at EOF. The complete executed sources, raw per-element results, exact requests, launch records, terminal states and streams are retained here.

| Population | Cases | Original job | Raw report SHA-256 |
| --- | ---: | --- | --- |
| Contiguous BF16 addition / in-place addition / first and second leaf backward | 75 | 1a286743c85-774e-3905 | 59854fcd35a90fa1a8d87fcfb3d55c954cebd7bfeedb144483ba99ef7d57488e |
| Incoming stride 2 or 3, with a matched contiguous control | 150 | 1a286780176-774e-3947 | 59f9b137747ef5cc47980de9ca1a2affbf5ef1f5f140706b02880753e4af5163 |
| Float32 to BF16 NaN conversion | 60 | 1a286743c85-774e-3905 | same complete contiguous report |

## Actual observed behavior

For each tested contiguous BF16 arithmetic segment, the first 32 * floor(length / 32) elements used NaN bits 0xffff; its remaining elements used 0x7fc0. Lengths 1, 2, 3, 4, 7, 8, 15, 16, 17 and 31 were entirely scalar; length 32 was entirely vectorized; lengths 33 and 63 had a 32-element vector prefix; length 64 was entirely vectorized; length 65 had a 64-element vector prefix. Positive and negative signaling and quiet NaNs followed this same rule. Mixed inputs also retained the observed infinity, signed-zero and finite-addition results.

With incoming stride 2 or 3, every tested length used 0x7fc0 for arithmetic NaNs. Making the same input contiguous restored the 32-element prefix rule. Addition, in-place addition and the second leaf backward had identical complete result words in all 225 cases. The first backward preserved the incoming seed words, and gradient versions were 1 then 2.

All 60 float32-to-BF16 NaN casts produced 0xffff, including the single-element cases. This directly rules out a global change to the BF16 conversion constant as a fix for the separate incoming-gradient layout defect.

## Reference and integrity

The actual runtime identified itself as PyTorch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, Python 3.12.3, AVX2, one intra-op and one inter-op thread. The complete 209,530,490-byte wheel SHA-256 was 0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3. Seven complete installed core files matched their exact wheel members, including libtorch_cpu.so, libc10.so, libtorch_python.so and the loaded _C extension. Their whole hashes and physical identity records, and the unchanged wheel/source checks, are in the complete reports. This establishes the selected recorded inputs; it does not claim a full reference-environment qualification.

Both complete reports were read to EOF with a pinned immutable file version, every range SHA-256 checked, then independently parsed and all 225 per-word layout results and 60 cast results checked. Both actual executed-source copies were separately read to EOF and matched the intended complete source bytes. Six exact inverse edits recover the entire contiguous diagnostic source from the strided source.

A transient SSH failure on one strided report range was resolved by retrying the same immutable range; it did not restart either numerical job. The earlier strided source write returned a transport failure; an explicit read established that the path did not exist before the successful create-only write. Each numerical job has one original idempotency key and one launch.

## Scope and connection to the native failure

The earlier special4 failure tuple means Torch wanted 0x7fc0 and HIA produced 0xffff. These fresh reference observations support preserving the incoming gradient's original layout when selecting the arithmetic path. They do not execute or qualify a revised HIA binary. The original special4, original 876-case population, full original35 chain and full PyTorch rewrite remain separate qualification requirements. No production source, existing execution marker, shared reference installation or other running task was changed by these diagnostics.
