# e157 public optimizers offline release

This self-contained release installs the fixed e157 HIA runtime, its verified MOV32 native image, the complete source package, and the unified Python client. The client includes SGD, Adam, AdamW, RMSprop and Adagrad. Its numeric operations execute in HIA.

## Fixed contents

| Component | Exact identity |
|---|---|
| HIA runtime | 16,107,085 bytes; SHA256 `e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719` |
| Source profile | 38,681 bytes; SHA256 `7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8` |
| Native image | 16,666,624 bytes; SHA256 `186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6` |
| Unified optim.py | 77,590 bytes; SHA256 `3c6160b4ce81bbd239bdba1d2f5045676085cd5b494e42f46d39d70f3ed02102` |
| Release ZIP | 9,305,633 bytes; SHA256 `c767358e443bfda06cd938f4094d6fab1457dee5fcec90905788e96992b473b7` |
| Manifest | 60,887 bytes; SHA256 `0b7008ceb498498e69c52e6db9bd22183449fc6dcca660677b814272d57e68fb` |
| Installer | 8,036 bytes; SHA256 `0dd13c11326c0dfd1c77b21dab2dbb2ea5e76cb13e4ae3e3b37dab2aa052ff5d` |
| Bound source ENTRY | 11,421 bytes; SHA256 `63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda` |

The archive has **130 files / 51,045,327 decoded bytes**: 113 source-package files, 14 Python client files, the native image, LICENSE and NOTICE. The source population is 4,634 functions, 45,030 blocks, 213,070 instructions and 64 units. All original 14 limits remain present, including the 16 MiB image limit. This image has 110,592 bytes of headroom.

The complete e157 source package and native image are copied without modification. This release preparation does not compile or link. Its profile binds the existing 716,800-byte MOV32 compiler and the original linker. A later compiler, profile or image requires a distinct release identity and verification.

Compared with the prior 8b83 release, 19 archive member records change and 111 remain identical. All 130 file modes and paths remain the same. `RELEASE_PARENT_COMPLETE_RELATION.json` provides the complete old/new manifests, all member changes, and complete README relation. Earlier source derivations and their application identities remain independently recorded.

## Offline installation

Keep the complete `release-v1/` directory: MANIFEST.json, INSTALL.py, ENTRY.py and all **48** ordered JSON parts. Run:

```sh
python3 /path/to/release-v1/INSTALL.py --output /path/to/a/new/installation
```

The destination must not exist. Installation requires no network or historical CI artifact. The installer reconstructs the whole archive, verifies every transport hash and offset, checks all member CRCs, complete DEFLATE EOF, content hashes, normalized paths and file modes, then reads back all 130 installed files. `RELEASE.json` retains the exact manifest bytes, and `INSTALLATION.json` records the installation.

The actual package build, session61450, passed in 4.309232 child CPU seconds and 4.340696224 wall seconds. Installation session57150 passed in 2.002352 child CPU seconds and 2.016100685 wall seconds. Both used 60 CPU seconds, a 90-second alarm and supervisor bound, 512 MiB address space and nice19. The installation destination was new.

## Unified client relation

The three e157 application cohorts used the 77,788-byte root client. The unified client changes one method, `Adam._parameter`, by removing its obsolete high-rank Half/BFloat16 rejection; the associated class documentation changes with it. All other method bodies and the other 13 modules are byte-identical. The complete old/new optim.py texts and exact two-edit inverse are retained in `CLIENT14_COMPLETE_INVERSE.json`.

The unified client is the exact client used by root's separately completed e157 layout12/108-stage native check. That whole-client provenance is bound by `basis/CLIENT14_CAPTURE_INDEX.json`. This release additionally tests its installed copy with the single original case00; the complete fixed12 reference file is still read and checked, and the chosen fixture, numeric comparisons, state snapshots and cleanup functions are unchanged.

## Actual installation and client checks

| New execution | Complete result | Total child CPU | Wall time |
|---|---|---:|---:|
| Installed smoke9177 | Original F32 and BF16 SGD cases; 64 frames; both exact dyadic results | 3.669706 s | 3.685029025 s |
| Unified case00, session74855 | Original Half rank5 transpose case; 9 stages, 795 frames, 3 Adam steps and 9 public53 successes | 4.324702 s | 4.922785235 s |

Both retained 90 CPU /120 worker alarm /150 outer seconds, 2 GiB address space and nice19. Both exited zero, produced complete actual stdout/stderr EOF, reaped their children and completed cleanup. No retries occurred. The two-case smoke used the installed executable. Case00 used the installed client and the original native path with exactly the same executable bytes; its existing complete source/image binding remained unchanged.

Case00 checks initialization, two steps, both zero_grad forms, a no-gradient step, a new gradient, state_dict/load_state_dict, the post-load step, ordinary state aliases and final close. It reuses the original fixed Torch reference without executing Torch again.

The independently completed e157 Adagrad20/180, low-precision SGD20/140 and RMSprop20/180 cohorts are recorded in `e157_adagrad_sgd_rmsprop_complete_custody_v1`. Their same-image results remain separate from these installation checks. Their SGD, RMSprop and Adagrad client methods are unchanged in the unified client.

## Preserved preparation failure

Preparation v1 stopped before copying files or running native code. It allowed only the method guard deletion and correctly rejected the additional class documentation change in the actual unified client. Preparation v2 binds both exact edits and preserves every other byte. Its full source inverse, the original failed request/terminal/streams, and its successful 1.258993-child-CPU-second execution are retained. The source/image package and optimizer algorithms did not change during this correction.

## Complete records and publication

The validation I/O capsule contains all **30 original files / 1,486,739 decoded bytes**, plus its census. Its 167,755-byte ZIP has SHA256 `7a13a8556c7a679f07245d2a7977e17f9e7a316a3bb1c4d2fae8dc7cff1609bf`. This capsule contains the two actual process trees, reports, requests, responses, transport records and streams. It does not repeat the source/native release archive.

Capture and independent restoration both passed under their original 60 CPU /90 alarm /120 outer /512 MiB limits. The archive and every original member were fully checked using CRC, SHA256, Git blob identity and complete readback. Historical physical metadata remains in the exact raw census; restored files have new physical identities.

This is a finite validated installation and application scope. It does not change registry admission or claim universal PyTorch, Owner, or aggregate-cgroup qualification. Torch, source VM, old application cohorts and native65 were not rerun for this release. Main/default promotion is performed by the root agent from the reviewed install ledger.
