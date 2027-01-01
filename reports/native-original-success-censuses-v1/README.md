# Complete original native artifact censuses

The three original ZIPs were downloaded through the official artifact endpoint, checked against the exact whole ZIP byte count and SHA256, read through every ZIP member to CRC/EOF, and restored without rewriting original contents. The reader did not execute a source model, compiler, linker or application.

| Original run | Artifact | Original ZIP bytes | Members | Fixed source / result |
| --- | --- | ---: | ---: | --- |
| [53087361097](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53087361097) | 18381258818 | 48,356,834 | 803 | ee60db8a runtime; full64 compile/link and machine readback |
| [53087361072](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53087361072) | 18382311829 | 53,866,778 | 873 | 6e6f5e92 runtime; full64 compile/link and machine readback |
| [53093608357](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53093608357) | 18382929914 | 38,294,079 | 134 | private typed28 source model, native build and independent readback |

The two complete64 runs are fixed to head f052b6194ccf1649939bd836fda44b03b79ff431. Each complete image is 16,719,872 bytes. The original image cap is 16,777,216 bytes, leaving 57,344 bytes. Neither source is the later 4,512-function layout-cache candidate. The new candidate requires its own actual compile and original size checks.

The typed28 run is fixed to head 0a6c3ff625913951deb7918c324cdc92b88faf1e, job164410543359, attempt1. Its original report says PASS_PRIVATE_ONE_OBJECT_LINK_AND_ALL28_MACHINE_RECORDS; the independent readback says PASS_COMPLETE_PRIVATE28_MACHINE_STACK_AND_ORIGINAL_STARTUP. No application execution or runtime qualification is inferred.

Each COMPLETE_ORIGINAL_CENSUS.json preserves all original outer paths, sizes, CRCs, SHA256 and Git blob identities. The corresponding exact original ZIP and byte-identical restored files are on ai395 under /tmp/heptatorch-native-success-original-cp167-v1/artifact-<artifact-id>. These are remote custody directories. This Git package contains complete censuses, not all original ZIP bytes. Nested archives are covered by their whole outer-member identity here; this census alone does not assert independent nested expansion.

The two old strict-scope elapsed fields (994.653316527 and -15.166057468999998) are preserved as originally emitted. Their producer reused its monotonic start variable for a source byte offset. The separate minimal clock repair does not rewrite or retroactively recompute those historical values. Compiler/linker child records and original process boundaries remain separately reviewable.

The generic reader source and each launch/status/stream record accompany the censuses. Signed artifact URLs are not committed.
