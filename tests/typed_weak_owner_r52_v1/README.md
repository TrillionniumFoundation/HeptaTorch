# Typed WeakTensor and StrongHold lifecycle

Both R51 clients pass **38/38** cases on the freshly compiled native image `b9f3d4c5d38b348c881b0e7af71c93bb79d2a3460d422f23862ccd5b4b492099`. The population is fixed: empty/nonempty tensors for all 17 public dtypes, plus four rank-six F32/F64 controls.

Each case creates a WeakTensor and two independent StrongHolds, releases the Tensor before those strong references, checks complete eight-word Storage records, requires status 6 after payload expiry and status 1 after weak-handle release, and completes eight live/final Owner audits and clean process shutdown.

| Client | Original R51 | Intermediate image | Final image | Final frame pairs |
| --- | ---: | ---: | ---: | ---: |
| Matching | 6/38 | 20/38 | 38/38 | 1,128 |
| Canonical | 6/38 | 20/38 | 38/38 | 1,060 |

All six runs preserve **228 native processes and 4,808 complete frame pairs**, including all failures. The final pair includes **608 successful Owner audits**. Parameter casts, optimizer integration and full PyTorch acceptance remain separate checks.

Build with the [portable source entry](../../tools/current_runtime/half_parameter_r52_v1/README.md), then run:

```sh
python3 -I -S -B tests/typed_weak_owner_r52_v1/run.py \
  --client /absolute/fresh/r52-native/composition/candidate/client14 \
  --binary /absolute/fresh/r52-native/native/heptatorch \
  --expected-sha256 b9f3d4c5d38b348c881b0e7af71c93bb79d2a3460d422f23862ccd5b4b492099 \
  --output /absolute/fresh/r52-matching-owner
```

Repeat with `canonical-client14` and a fresh output. [MANIFEST.json](evidence/MANIFEST.json) indexes the [complete archive](evidence/COMPLETE_RECORDS.tar.xz), including all frames, processes, case reports, both fourteen-file clients, controllers, native function bodies and build records.

Run `python3 -I -S -B tests/typed_weak_owner_r52_v1/readback.py` for independent offline verification. It parses complete frames, including rank-N opcode-147 getters/releases, and binds every observed handle, Storage record, audit and refusal to actual replies. It preserves each historical failure status and does not execute new native tests.
