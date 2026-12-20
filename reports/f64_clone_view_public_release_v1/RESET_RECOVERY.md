# Release candidate recovery after the executor reset

The executor reconnect cleared the previous `/tmp` and `/dev/shm` filesystems.
The directories `/tmp/HeptaTorch-numeric-clone-release-v1` and
`/tmp/HeptaTorch-numeric-native-fix-v1` were subsequently observed to be absent.
The release increment had not yet been published to Git. Its complete raw test
traces, intermediate source copies, and build process receipts were lost.
They are not available as independently replayable evidence.

The conversation contains partial tool observations of those attempts. These
observations are retained here as recovery constraints, not complete original
receipts or numerical qualification:

| Observed item | Observation before reset |
| --- | --- |
| First release source | `19baf08ef7dd4fa43ecba6960b66f28ed99211768e4efdfcdb3e46f3e0658818` |
| First release ELF | 13,811,712 bytes; `be2cec553cbb99abf9c5f882ecdd7538b1abe61a6baf64ed122b449ea2499c46` |
| First release cold build | `PASS_NATIVE_BUILD_ONLY`; outer controller exit 0, 71.430252 s |
| First release resources | 32,420 external calls; 348 remaining against the unchanged 32,768 limit |
| Frozen release test source | 16,539 bytes; `6209359134dd74e6aae50e94d58b629cefc1b5eb14120968baba6723d2bccaae` |
| Release suite on basis 69b2 | 9 of 34 cases passed; 25 failed |
| Release suite on first candidate | 32 of 34 passed; `clone-and-view-release-after-backward` and `two-views-parent-then-view` failed with native status 9 |
| Unchanged focused20 on basis | 19 of 20 passed; `clone-parent-release` failed with native status 9 |
| Second release source | `36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5` |
| Second source manifest | 8,561 bytes; `c0cb7c6ce3dac42e358bc3495c172338a6172cbd5d8cfb712560e6b4fd8fe83b` |
| Second unit 04 source | 445,512 bytes; `b70a5e431aeb97c3b91b540aa970aa38c1161668a9c847baead844b2454849ca`; 256 signatures, 1,434 blocks, 7,080 instructions |
| Second cold attempt | 31 compiler processes completed with exit 0; the Python builder ended with signal 9 after 166.175087 s, without a controller timeout |
| Interrupted link | Receipt remained `LINKING`; link entry had `started=false`, both EOF flags false; no authoritative link terminal or complete ELF was retained |
| Interrupted link request | 17,203,196 bytes; `8dfa9521f80a2be529c0c852321792f50fd3e47a6d5bea262ddde90e0c602201` |
| Interrupted build stack inspection | maximum path 364,768 bytes; reserve 4,096; required stack 368,864 bytes |

The published basis remains recoverable from unreferenced commit
`cd13f5fceff12887e1219ba73b24cd2e1eeb6d49`, whose complete archive and 141 Git
files were previously read back byte for byte. A persistent, independently
restored copy is available under
`/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-numeric-review-v1/restored`.
The complete basis runtime, manifest, build receipt, and ELF were freshly read
there after the reset and matched, respectively:

- Runtime: 11,888,527 bytes, `d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53`.
- Manifest: 8,459 bytes, `e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052`.
- Build receipt: 47,598 bytes, `162dcdae8b27c9885743526cd6828bdd89301d40880844ef0a36631f4d95d5aa`.
- ELF: 13,803,520 bytes, `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b`.

Recovery uses a new persistent directory. Static changes will be reconstructed
from the recorded tool-call source and checked against the observed source
digests. Every subsequent compilation and numerical execution is a new run.
Successful reconstruction of bytes does not recreate the old physical files
or their execution receipts. Failed and successful new runs will be preserved
and published independently, without replacing the lost observations above.

The original published focused20 failure in cd13 remains part of that immutable
basis package. No default runtime, source33, original35, or full PyTorch
qualification is changed or inherited by this recovery.
