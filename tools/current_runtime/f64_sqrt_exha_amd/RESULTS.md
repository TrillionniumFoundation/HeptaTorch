# Executed result

The complete standalone CI passed on the measured default AMD EXHA profile.
The native HIA implementation produced exactly the same F64 words as the pinned
Torch oracle for every qualified output. This result establishes the scoped
backend compatibility described in the README.

| Check | Executed result |
| --- | --- |
| Original frozen matrix | 271 cases, 570,348 elements, zero Torch differences |
| Added profile coverage | 8 cases, 50,176 elements, zero Torch differences |
| Complete matrix | 279 cases, 620,524 elements |
| Complete transports | 3 sessions, 8,684 frames, all process EOFs successful |
| Cold builds | 892 functions, 19 objects; both complete images and all objects identical |
| Scalar primitive | Every 16,777,216 normalized F32 word checked by RSQRTSS |
| Packed primitive | Every same 16,777,216 word checked by RSQRTPS against the scalar table |
| Rare initial seeds | All 512 independently checked with exact integer arithmetic |
| Source mutation controls | 11 current-layer rejections plus 27 retained RNE-layer rejections |
| Independent reference boundaries | 18 retained checks |
| Positive finite reference evaluations | 492,780 exact RNE calculations and 985,560 wrong-neighbor rejections |
| Input mutation/version behavior | Shared version increment, new result sees mutation, old result stays unchanged |
| Transaction/lifetime behavior | Prefix rollback, base/view releases, surviving outputs, stale-handle refusal |
| Allocation behavior | Actual `RLIMIT_AS` refusal, unchanged owner, identical-request recovery |
| Retained routes | F64 square, reciprocal, sign; F32 sqrt; same-frame two-sqrt chain |

The native source SHA256 is
`d6956443542b2e2f9f3eef45f135904506bb43c443ca890de5f90513ccd6c791`.
The ELF SHA256 is
`5087c34ca08eff50509850faf8f5befd8c94a6129c820b10c4ec4cfbe58429e3`.

Mathematical RNE remains a separate result. This profile deliberately reproduces
the default Torch backend's 10,260 non-RNE words: 9,826 in the unchanged original
matrix and 434 in the added coverage. Every deviation is retained in a complete
JSONL stream, with the input, native word, Torch word, exact RNE word, and a
separate less-than-one-ULP assessment. The report therefore says
`native_exact_torch_qualification=PASS` and `native_rne_qualification=FAIL`.
The original RNE implementation and its original strict Torch failure remain
unchanged.

The [fresh execution archive](evidence/revalidation-20261206/manifest.json)
retains both complete cold builds, all native and oracle streams, every observed
RNE deviation, the full scalar and packed primitive checks, and the exact
executed source inputs. Its independent [reader](evidence/revalidation-20261206/verify_archive.py)
checks every part and every member byte and mode without extracting or executing
archive members. The [run receipt](evidence/revalidation-20261206/ci.json) records
the successful complete invocation. The preceding exact-RNE implementation and
its strict Torch failures remain in `../f64_sqrt/`. The qualified profile remains
the measured AMD/MKL configuration described in the README; other CPU/backends
and the full PyTorch system contracts still require their own implementation.
