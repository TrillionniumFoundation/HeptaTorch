# Alpha capacity and complex retained-gradient composition

This entry combines the existing 272-function alpha-equivalent block-sharing layer with the three-function complex ToCopy retained-gradient implementation on the complete `41fabec9` parent. Both original packages remain unchanged. The generated native source contains the retained-enable path for complex64/complex128, complex assignment admission, and delegation to the existing two-lane complex gradient adder.

## Build the combined source

```sh
python3 -I -S -B tools/current_runtime/alpha_complex_retained_source_r47_v1/SOURCE.py \
  --base-assembly /absolute/complete41fa/candidate \
  --base-index /absolute/complete41fa/STATIC_SOURCE_INDEX.json \
  --output /absolute/fresh-combined-output
```

The parent supplies all 82 original source files and both 14-file clients. The original capacity entry accepts explicit relocation of the 110 file paths and the parent provenance locator, while preserving every nonlocator index field, file size, and digest. The output directory must be fresh and separate from the parent and package. Enforce the original source run's 180-second and 2-GiB bounds in the invoking supervisor and preserve its actual process record.

The entry actually executes the frozen capacity controller and its existing source controls, then replays the retained-gradient package's complete source inverses and bounded caller models. It applies the three complete functions to both the aggregate and owning units and adds one exact import of the existing complex adder. All 4,455 original function signatures, all 64 original units, all fourteen original resource limits and the original 2,047 SSA index bound remain fixed. The builder checks the resulting module graph, including the explicitly added complex-adder dependency.

The default combined source has 4,455 functions, 44,236 blocks and 210,532 instructions. The expected counts come from the two frozen source layers and are checked against the generated complete aggregate. Both application orders must produce identical bytes, all 110 final files are reread, and the complete output must invert to the original parent. All 28 client files remain unchanged.

## Explicit overlap exclusions

Subsequent high-rank changes may need the exact parent bodies of functions that were compacted by the capacity layer. The following functions can be explicitly restored before feature composition:

- `rankn_cast_ad_header_r46_v1`
- `normalization_cast_local_r46_v1`
- `native_f32_nograd_fill_admit_v1`

Pass `--exclude-capacity-function FUNCTION` once per required function. The original 272-function gate still runs unchanged. The combined report records every restored complete function, original and capacity hashes, exact block/instruction cost, the final active capacity population and its unchanged-function count. This option preserves a precise preimage for a separately verified feature layer; it does not apply that layer itself.

## Controls and output

```sh
python3 -I -S -B tools/current_runtime/alpha_complex_retained_source_r47_v1/test_source.py
```

Ten controls use both complete frozen owning units, execute real alpha transformations, check that the two feature orders agree, and reject changed or duplicated definitions, missing owners, changed body identities, missing import preimages and mutated inverses. They also check that unrelated files and input mappings remain unchanged.

`candidate/` contains the complete source and paired clients; `STATIC_SOURCE_INDEX.json` binds all 110 output files. `REPORT.json`, `HANDOFF.json`, the module/SSA/declaration proofs, and the lossless complete source inverse preserve the actual source execution. The original capacity output stays under `capacity/`.

Cold compilation, linked image size, both original318 native populations, highrank196, and original16/full3043 require separate executions against the resulting image. Their fields stay unset in this source entry. No production acceptance counter is changed.

## Native retained-gradient regression

After a complete cold build, run the paired client and newly linked executable:

```sh
python3 -I -S -B tools/current_runtime/alpha_complex_retained_source_r47_v1/probe_native.py \
  --client /absolute/final-assembly/client14 \
  --native /absolute/new-native-image \
  --native-sha256 EXACT_IMAGE_SHA256 \
  --output /absolute/fresh-native-results
```

Repeat with `canonical-client14`. Each role runs sixteen cases: both C64/C128 conversion directions, ranks 0/1/2/4, and direct/two-layer cast paths. Each case retains the computed cast tensors, backpropagates twice, and compares all leaf and retained gradient bytes to exact representable analytic expectations. Cleanup releases all handles and requires the native Owner audit. Full request/response traces and every failure remain in the result directory. These are new targeted regressions, separate from the unchanged original318 and original196 populations.

## Recorded combined execution

The complete source entry actually passed in 72.0195 seconds with a 180-second wall timeout and 2-GiB address-space limit. Its final source index is `db418a5574f587c94038f0ce157a437555e0e991ff8161563c6f1e12ffa45282`: 4,455 functions, 44,236 blocks, 210,532 instructions and 24,988 external calls. All 64 original units, fourteen resource bounds, declaration uniqueness and native SSA limits passed. The two transformation orders agree byte for byte; 4,180 functions and both complete clients remain unchanged. `evidence/SOURCE_REPORT.json`, the actual process receipt, raw output and index retain this execution. All ten composition controls were executed again and passed.

The fresh combined image `70db1506b9eebbe4f8feda42f283b9acb22f634db4fdd92f775987ab650101b6` has 16,711,680 bytes and 65,536 bytes of headroom within the unchanged 16-MiB bound. Its independent 64-compiler/one-linker build is recorded by the integration coordinator. The original image `4966179e…` has 4,096 bytes of headroom.

| Actual native population | Original image, client / canonical | Combined image, client / canonical |
| --- | --- | --- |
| Half/BFloat16 to C64/C128 retained gradients, ranks 0/1/2/4, two backward calls | 0/16 and 0/16: `retain_grad` rejects with native status 9 | 16/16 and 16/16, with 64 exact gradient-byte checks per client |
| C64/C128 conversion and conversion-chain proposal | 0/16 and 0/16: the preceding cast rejects with native status 5 | 0/16 and 0/16: the preceding cast still rejects with status 5 |

The half/BFloat16 cases use `probe_half_to_complex.py` with the same arguments as the native command above. The expected leaf gradient is the real part of the complex seed, rounded to the source storage dtype; retained gradients keep both complex lanes. Inputs and seeds are exactly representable, and both backward calls are checked. All handles are released and native Owner audits pass. The separate complex-to-complex cases preserve a forward-domain blocker and do not qualify the added retained-gradient path.

`evidence/NATIVE_EXECUTIONS.tar.xz` preserves all 800 original report, process, request/response, trace and stream files from these eight executions. `NATIVE_ARCHIVE_INDEX.json` records every original member's size and hash, all population results, the archive hash and a complete byte-for-byte archive readback. The archive contains 1,788,118 original bytes in a 40,632-byte compressed file. These results remain bound to the identified image and two exact clients.

`evidence/COLD_BUILDS.tar.xz` and `COLD_BUILD_INDEX.json` preserve both independent cold builds: the original `4966179e...` image and the combined `70db1506...` image. They include the full 65-process build records, all stderr streams, and the actual supervisor receipts and stdout/stderr. Before archiving, all 128 object files and both native images were reread against their recorded sizes and hashes. The complete archive was then read back member by member. The combined build used 54.1671 seconds; the baseline used 62.3890 seconds. Both used a 600-second wall limit and 4-GiB address-space limit, while preserving the fourteen compiler/linker limits.
