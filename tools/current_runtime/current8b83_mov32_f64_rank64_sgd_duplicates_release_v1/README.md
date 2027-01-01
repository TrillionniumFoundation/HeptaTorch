# current8b83 MOV32 F64 rank64 and duplicate-SGD offline release

This is a new, self-contained **130-file** offline installation. It contains the exact root-v2 HIA source package, its completed native image, and the client that retains same-group duplicate-SGD behavior while enabling the validated F64 Adam/AdamW rank5–64 path. Existing releases and their workflow identities remain unchanged.

## Fixed contents

| Component | Identity |
|---|---|
| HIA runtime | 15,869,210 bytes; SHA256 `8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd` |
| Complete source profile | 129,472 bytes; SHA256 `6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b` |
| Native image | 16,445,440 bytes; SHA256 `663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057` |
| Installed optim.py | 43,041 bytes; SHA256 `c6e85cb582b6a213d66065d1e3dcc86cd5bdbc52a4368cf23f5b6bb160a949e0` |
| Release archive | 9,200,031 bytes; SHA256 `a8b764c525b4f6e1d8b34971c98e5358a6dd79fb78519627621c0f649958a69a` |
| Manifest | 60,512 bytes; SHA256 `26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac` |

The 130 members comprise **113 source-package files**, **14 executable-client files**, the image, LICENSE and NOTICE. They decode to **50,392,025 bytes**. The source population is 4,540 functions, 44,506 blocks, 210,363 instructions and 64 units; all original14 limits are retained.

Compared with the prior duplicate-SGD release, exactly seven archive members change: the image, executable-client optim.py, source PROFILE, source manifest, aggregate runtime, numeric_capacity_partition_r40_v1 and scan3920v1_26. All other members and modes remain identical. The 113-file source package is copied verbatim from root's validated v2 package; this release task does not change HIA, compile or link.

## Offline installation

Keep the full `release-v1/` directory, including its MANIFEST, INSTALL.py and all 47 ordered JSON transport parts. From any location, run:

```sh
python3 /path/to/release-v1/INSTALL.py --output /path/to/a/new/installation
```

The destination must not exist. The installer requires no network and no historical CI artifacts. It reconstructs the entire archive, verifies all transport SHA256 hashes and offsets, checks every member's CRC, full decompression EOF, bytes, mode and normalized path, then verifies all 130 written files. The installed `RELEASE.json` is identical to the pinned manifest; `INSTALLATION.json` records the actual operation. The source ENTRY is included separately in `release-v1/` and differs from the original only by the exact new profile binding.

The actual installation for this delivery is `installed-v1/`. It passed a new installation run under the original 60 CPU /90 alarm /120 outer /512 MiB limits. No existing destination was overwritten.

## Actual installed application checks

| New identity | Complete observed result | Total child CPU | Wall time |
|---|---|---:|---:|
| Smoke session37248 | Float32 and BFloat16, two cases, 64 frames, both exact dyadic results | 2.631244 s | 2.6483902649997617 s |
| Unique-SGD48 session50957 | All 48 cases, 5,640 frames, 88 successful version4 updates | 15.467181 s | 17.534825524999178 s |

Both use the original **90 CPU /120 alarm /150 outer /2 GiB**, nice19 limits. Exit0, complete actual stdout/stderr EOF, child reap, process-group removal and zero retries are preserved. The unique48 case definitions, independent rational/dyadic numerical oracle and every numerical/stream function are unchanged. The smoke's numerical cases and its full source check are also unchanged.

The client, source and image bytes also match the separately completed F64 high-rank native20 session45596: 20 cases /180 stages /15,027 frames /60 Adam updates /180 public53 observations. That evidence is included as provenance. It was not rerun as an installed20 test.

## Preserved failures and exact fixes

The first unique48 preparation reached no native session and no case: its old inline byte-length check still expected 16,441,344 bytes although the image SHA had been updated. Its original FAIL report, terminal, stdout and request remain in `actual-unique48-v1/`. The v2 worker changes that complete identity-check line to the correct 16,445,440-byte image. The corrected generator contains the same exact substitution. All numeric and protocol algorithms remain unchanged.

The additional preparation initially used ast.literal_eval on the original generator's explicit dict(...) pin expression and stopped before producing a request or running native. Its complete actual stderr and terminal are retained. The subsequent preparation accepts only the exact dict keyword AST shape and evaluates its literal values; it proved that the corrected generator recreates the actual v2 worker byte-for-byte and re-read all installed130 inputs. No application was repeated to repair either preparation issue.

Use `REQUEST_UNIQUE48.v2.json` and `unique48-controls-v2/CHECK_NATIVE_API48.py` when inspecting the successful installed48 identity. Historical root-level CHECK_NATIVE_API48.py and REQUEST_UNIQUE48.json remain the preserved failed-preparation version. The corrected full preparation source is `BIND_INSTALLED_REGRESSIONS.corrected.v2.py`; its literal-reader correction is separately recorded in PREPARE_REQUEST.v3.py and its complete inverse.

## Complete custody and boundaries

The read-only custody run, session40558, passed in **6.604975 CPU seconds /7.359917966998182 wall seconds**, under the original 30/45/60-second, 256 MiB bounds. It re-read all 47 release parts and all 130 full member bodies, compared the actual installed files, replayed all original48 raw-wire audits, and checked both smoke streams.

The separate I/O capsule contains **417 members /26,546,649 decoded bytes**. Its nine base64 parts reconstruct **4,369,376 bytes**, SHA256 `a10abd0a3c9f46575d1ec957f8fca348fc761539db58ceec3d9e8c3a127deb94`. The index preserves every original physical source identity, member CRC, SHA256 and Git blob SHA, including both failures, full successful original streams, controls, complete source inverses and installation receipts.

This release records these finite application checks. It does not add a registry qualification, claim universal PyTorch/Owner coverage, or infer aggregate-cgroup qualification from local limits. No new Torch, VM, duplicate26, Adam28 or full lowprecision20 run occurred. Root owns all main/ref publication; this delivery only creates immutable blobs and a complete install ledger.
