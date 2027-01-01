# Low precision SGD version 5: committed error order and complete original failures

This isolated candidate extends the existing public 61130 record with explicit version 5 for dtype 5 (Half) and 6 (BFloat16). Versions 1–4 and all 4,525 original function signatures remain unchanged. The 48-byte payload and the original 14 resource limits are retained.

The complete v3 runtime is 15,789,215 bytes, SHA256 015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095. Its complete package has 4,539 functions, 44,723 blocks, 210,816 instructions and 64 units. Original source preparation and the full 113-file/64-unit gate both passed their original 10 CPU / 15 wall / 256 MiB budgets. All 109 unaffected files and complete source/profile/manifest inverses are preserved.

The new error-order path reuses the complete root r67_sgd_zero_stride_overlap_v4 helper. Only version 5 adds committed semantic error 611304; ordinary status 7/9 remains unchanged. The source is distinct from root's independently tested version-4 native image, whose qualification is not inherited.

## Actual fixed reference and source observations

The fixed Torch 2.15.0+cpu build d0f2af8b66b20da4baa50644c0cd3f887a2eae2e executed all 12 predeclared Half/BFloat16 × rank1/rank5 × parameter/buffer-overlap scenarios, including two successive errors per case. Complete reports and before/after installation identities are preserved.

The unchanged source VM executed each of those 12 cases once under the original 90 CPU / 120 child wall / 150 outer / 2 GiB / 20M VM-step bounds. Eight cases completed all seven public frames. Four rank5 parameter-overlap cases (3, 4, 9, 10) stopped at public 53 returning status 9 after their first semantic 611304 reply. Their preceding parameter, gradient and momentum values and versions match the actual fixed reference in all eight explicitly compared snapshot fields. The failed cases remain failures. Python frontend state dictionaries and actual host Owner transactions are not claimed by this source observer.

A separate bounded diagnostic reused the exact saved case03 snapshots, without reexecuting SGD. It called public 53 under both complete original 9f61 and candidate 015 sources at three points. Fixture completion passes in both sources; immediately after public 92 gradient assignment, both return status 9; after the new SGD semantic error, both still return 9. The diagnostic completed six frames, exit 0, CPU 39.360715 seconds / wall 41.368346646 seconds. This locates the original audit mismatch before new SGD: a rank5 zero-stride Half leaf with a newly attached gradient is rejected by half_dtype_audit. Repair of that source admission remains separate work. No Owner or native qualification is granted here.

## Complete custody

The 12 individual complete capsules preserve every original file, raw frame, trial Owner and trace from all eight passes and four failures. The separate complete v3 source/reference/diagnostic capsule contains 182 members and the entire 113-file candidate package: 9,876,431 bytes, SHA256 ab02c34fcc834cebd03d1785ab33b69f90a40fd7b9e989d03d2213d6d872b1fd, restored by its 19 JSON transport parts. Every archive member was read fully with CRC, SHA256, Git SHA and final physical-source checks; every delivered Git blob was read back in full. The source VM was not rerun during custody capture.

Earlier primitive 560-case numeric evidence and public20 reference/first public-source failures remain in their earlier immutable deliveries. This checkpoint does not overwrite them or claim that the full public20, native image, host Owner, whole SOURCE or declaration registry gates are closed.
