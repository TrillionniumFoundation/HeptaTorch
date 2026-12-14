# Actual common2026 transpose build and native execution

This is a new local execution of the exact HIA source. Earlier candidates retain their own identities and results.

| Item | Actual result |
| --- | --- |
| Source | 6,350,899 bytes; 2026 functions; SHA256 `1c397db2248bdaa0ad0520dd4081dae5dd6e687f53581610553e4eac01aaab11` |
| Cold build | 37 new objects, one link; every tool exit 0 and complete stdout/stderr EOF |
| Executable | 7,798,784 bytes; SHA256 `abaabf86be6061751f13a272c70f776a8a655f01046201df89bc52ee5f5082e9` |
| Native cases | 72 fixed cases × two release orders = 144 complete lifetimes |
| Ownership | 9,936 complete 17-field snapshots; 12,585 Owner reads; 864 committed creations and releases |
| Transactions | 144 successful-copy late-frame rollbacks; 144 real stale-handle refusals |
| Processes | 145 native children; supervisor exit 0; both streams reached EOF; no forced cleanup |
| Independent upstream reference | Not executed in this local run |
| Complete-contract qualification | Unchanged: 0/2590 declarations, 0/688 derivatives, 0/17 systems |

## Complete original artifacts

[cold-complete.tar.xz](cold-complete.tar.xz) is 4,585,200 bytes, SHA256 `fc698df05d8d0a0ea064f6f1a6618523cd8a6f53fc479ce69c68e1216d320d6b`. [cold-archive-members.json](cold-archive-members.json) lists all 186 original files (62,886,736 bytes). Every archive member was decoded and completely rehashed. It includes complete source, lineage, original tool-recovery records and binaries, fixed build inputs, all objects, executable, build manifest, process records and local controller.

[native-complete.tar.xz](native-complete.tar.xz) is 1,643,740 bytes, SHA256 `5ead0c97b2d2ca91ae9f42fb805ec3fc01574febc3a3107c8b47f627641fbe4a`. It contains all 3189 original qualification files, three supervisor files and 12 frozen test sources: 3204 original files / 99,413,562 bytes, plus the full member manifest. All 3205 archive members were read completely and checked; all original file and directory identities remained unchanged. This preserves every original frame and compressed Owner body. Both complete binary Git blobs were independently read through the public GitHub API and verified by byte count, SHA256 and Git object identity.

The [native summary](native-summary.json) binds the full original report; the [supervisor](native-supervisor.json) records the actual process outcome. Frozen sources are published under [tests/transpose_copy168_common2019_v1](../../tests/transpose_copy168_common2019_v1/).

## Execution profile and remaining scope

[execution-profile.json](execution-profile.json), [cold-result.json](cold-result.json), [fixed-build-inputs.json](fixed-build-inputs.json) and [original-local-controller.py](original-local-controller.py) preserve the actual local build: 1536 MiB address-space limit, 900 CPU seconds per process, 64 MiB individual-file limit and 512 MiB minimum available capacity. Existing backend limits, the 8 MiB image/stack bounds and 16-parameter limit remained unchanged. The earlier remote own1565 attempt failed its original 16 GiB capacity precondition; this local execution does not alter that failure or satisfy that separate gate.

The finite native suite covers six dtypes, positive/negative/equal axes, contiguous/strided/overlap/empty/zero-stride examples, independent storage mutation, release order, protocol refusals and rollback. It does not establish independent Torch agreement, allocator-capacity faults, private-dtype/rank-65 operator fixtures, automatic differentiation or full PyTorch compatibility.
