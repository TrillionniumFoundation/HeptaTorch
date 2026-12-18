# Actual fixed reference and retained failed 3424 comparison

The original fixed Torch run 1a28849f659-774e-4bbe finished successfully with all eleven unchanged original predicates, complete private custody equality, 16 cases and 187 snapshots. Both full reports and the complete 544287-byte optimizer trace were fetched and SHA256 checked. The original lock was released by that completed run.

The native 3424 comparison 1a2886f73b4-774e-4cbf executed all 16 cases, 187 snapshots and 1962 frames, and exited 1. It passed 14 cases and retained exactly two signed-zero differences in exp_avg: adam-signed-zero-1[0] index 0 and adam-signed-zero-33[0] index 32. The reference is 0x00000000 and native is 0x80000000. The complete 466137-byte native trace was fetched and SHA256 checked. No case or threshold has been relaxed.

All standard nonbinary beta/epsilon multi-step cases, both ordinary finite controls, empty/None/zero behavior and the NaN-category cases passed within the preregistered policy. This does not qualify either failed signed-zero case. Ordinary Adam shares the same lerpf implementation; separate ordinary signed-zero controls are preregistered in tests/owned_adam_lerp3424_v1.

The ten torch.maximum probes are actual reference observations. Their scalar/AVX2 signed-zero and NaN-bit differences do not establish an independently qualified native maximum API. The recorded comparison policy treats NaNs by category and signed zero exactly.

Complete raw stdout/stderr bytes and authoritative outer terminal statuses are retained. Artifact pins in the reports identify additional detailed process files remaining on the H host; this evidence directory does not claim to copy every referenced H artifact. No global PyTorch rewrite completion is implied.
