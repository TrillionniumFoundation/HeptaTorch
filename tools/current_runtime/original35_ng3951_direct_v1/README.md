# NG3951 original-format direct cold builds

The original35 qualification readers consume the full build.json format emitted
by the original direct builder. This entry runs that unchanged builder twice on
the fixed NG3951 source, retains both actual records and supplies a complete
canonical800 source inverse. The public 535-case entry has its separate original
execution and remains available under f64_clone_dirty_public_v1.

## Completed actual build

Five original-supervisor phases passed: prepare N, prepare NG, source admission,
the first cold build and the second cold build. The actual driver took
30.412287235 seconds; the enclosing original controller recorded
30.474339176 seconds, exit 0 and empty stderr.

| Item | Observed result |
| --- | --- |
| Complete source | 3,951 functions / 13,023,463 bytes |
| Reachable source | 3,747 functions / 11,882,484 bytes |
| Cold builds | Two new builds, each with 31 units |
| Original compiler/linker processes | 64, all successful with complete streams |
| Compared products | 66 complete byte-and-mode-identical pairs |
| Original resource limits | All 14 preserved |
| Canonical source inverse | All 800 functions retained; 133 changed bodies and 2,947 added reachable functions classified |
| Registered preparation/build inputs | All 393 retained and independently reread |

The native executable is 13,795,328 bytes with SHA256:

866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac

The complete source SHA256 is:

7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235

The reachable source SHA256 is:

0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3

The 66 pairs comprise 31 unit sources, 31 compiled objects, the aggregate source,
the actual source manifest, the complete link request and the executable.
Both records are produced by fresh executions of the unchanged direct builder.
The original strict reader's admit_build body is unchanged; its only module
edit binds the already established image16 linker. The complete forward and
inverse edit is preserved.

The complete canonical800 transition retains every old definition and its
original order. Its six explicit envelope edits admit the actual source and
all 31 objects. The restore function is unchanged. The recorded forward and
inverse reconstruction compares entire source bytes.

## Restore and verify all originals

```sh
python3 -I -S -B tools/current_runtime/original35_ng3951_direct_v1/verify.py \
  --restore /absolute/path/to/new-restoration \
  --report /absolute/path/to/new-audit.json
```

The reader restores all 479 original build/controller files and 84 additional
registered source/tool inputs: 563 members and 332,244,812 original bytes.
It checks every part, full container, complete raw tar, member byte and mode.
It then invokes the original strict build reader on both restored builds,
compares all 66 product pairs, reruns the canonical800 source inverse and
rereads all 393 registered inputs. It also verifies the five original phase
receipts and their complete stdout/stderr.

The completed independent execution is recorded in
evidence/complete-restored-audit-v1.json. An earlier independent restoration
and strict-reader execution are retained in evidence/primary-review.
These readers process the preserved records and do not execute the native
tensor program or transfer historical physical file identities.

The original gzip container remains preserved on H. Repository transport uses
XZ for the identical complete raw tar, plus a separate XZ for the 84 external
inputs. The metadata payload contains the original indexes and complete reports.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| Original gzip | 49,804,978 | d035598e6d9056f9fad99c88b068b74d7e704b675de957fbc9c3218b853069b0 |
| Exact original raw tar | 291,307,520 | 5150271913e91f7ac9f9300fa91373f69798cf38f9f8e1bb658c4b5da5fd3b8d |
| Original-files XZ | 3,217,688 | d0da06ad0b974098954f6b85f8959b241c11db8106ce3ba29e94906e50d55e5c |
| External-inputs XZ | 1,155,844 | 0a9caf7a37647506ad7bc309ff1787a9b78e23dbe9bdfc6b9bb83b007c3eba2d |
| Metadata XZ | 294,624 | 40652bbe2be379acf57ed697fcd97fc98b97c28ea3b647e77b40cb46073000e3 |

All 96 canonical base64 transport parts are included. The original index retains
the historical file metadata separately from each newly restored file.

## Run fresh original-format cold builds

Use Linux x86-64 and a new output directory. First obtain the completed M source
from the public matmul entry, then use the executed package restored above:

```sh
python3 -I -S -B \
  /absolute/path/to/new-restoration/originals/artifact-0/executed-package/run_direct_pair.py \
  --m-source /absolute/path/to/completed-matmul/source-matmul \
  --tools-basis /absolute/path/to/new-restoration/originals/artifact-0/native-first \
  --old-candidate /absolute/path/to/new-restoration/originals/artifact-0/candidate \
  --output /absolute/path/to/new-cold-pair
```

The M source must have projected SHA256
717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b
and complete-source SHA256
c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52.
The tools-basis directory supplies the exact archived compiler and linker.
The old-candidate argument supplies the unchanged stack inspector. Every
dependency is checked before use. A fresh invocation writes its own path-bound
actual-profile.json, both new build.json files and the full source transition.

## Qualification scope

This closes the original-format cold-build and canonical800 reconstruction
requirements for this exact source. The original 33 source admissions, original
1,124-case / 1,175-session F64 gate, and all 35 groups / 16,365 cases still require
their own complete same-build executions. The public 535-case run remains a
separate finite qualification. The default runtime remains 3844 and all complete
PyTorch subsystem contracts remain governed by the full acceptance ledger.
