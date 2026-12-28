# Complex seed aliasing on the current 64-unit composition

This increment reuses the existing `complex_retained_native_r50` HIA alias and
retained-gradient clearing changes on the public-cast/live-Owner composition.
It closes the 80 clear-gradient rejections and 12 exact seed-alias or gradient
version differences recorded per client on image `05ec`. The original
numerical controller now passes **160/160 for both clients** on the new image.

The new ELF is **16,736,256 bytes**, SHA-256
`e302da8ca50c42e98af164d2afec3287241d2b4ebc3784e01c63b2ac1fb3daa4`.
It leaves 40,960 bytes under the original image limit. The separate high-rank
35-function increment is not part of this image; its two overlapping functions
require a subsequent explicit composition.

## Reused native implementation

`upstream/` preserves the exact recipes and alias-copy body from commit
`107b28ac`. `PATCH_SPEC.json` pins complete before/after bodies for six functions:

- `normalization_cast_copy_r46_v1`: internal copy modes 2 and 3.
- `normalization_cast_seed_r46_v1`: explicit seed mode selection.
- `normalization_cast_step_r46_v1`: component-alias selection for kind 64162.
- `normalization_cast_capture_r46_v1`: first-leaf adoption of private gradients
  with a compatible layout.
- `normalization_cast_backward_r46_v1`: public-seed storage identity throughout
  the loop, including the required independent complex leaf copy.
- `complex_command_refusal_v1`: clearing through the existing strict cast-query
  validation path.

Ordinary copy modes 0/1 retain their behavior. Real-component aliases require
one element and the matching component dtype; other conversions use existing
allocation/conversion kernels. Retained nonleaf gradients own independent
data. Arithmetic, storage, versions and gradient operations execute in HIA.

The native source step preserves all 28 client files, the public opcode 60018
bridge and the Owner repair. It adds one import of the existing `bind_alias`
function, 11 blocks and 128 instructions. Final counts are 4,455 functions,
44,265 blocks and 210,874 instructions in 64 units, with unchanged function ABIs.

## Source, model and cold build

The actual source run took 16.428 seconds within 180 seconds and 2 GiB. It passed
the complete 110-file inverse, original 64-unit builder and all 14 limits,
module DAG, ABIs, declaration uniqueness and native SSA capacity (maximum slot
2047). The complete parent index is pinned and supports explicit assembly-path
relocation without changing the index bytes.

The model replays all six upstream edits exactly. It executes 6,523 copy
states, including 2,654 ordinary-mode states with identical complete results
and call traces; 324 capture states; 48 clear-dispatch states; and 189 public
seed capture-layout states. Six deliberate mode/count/rank/private-owner/stride
mutations are detected. Copy execution uses complete HIA bodies with synthetic
allocation/binding callees; clear and seed capture use bounded block entries.
These are not native Owner qualifications. `VM_ADAPTER.json` records the one
added `bool.not` interpreter operation, and `CONTROLLER_ADAPTER.json` records
the explicit reversible source-controller adaptation.

The fresh build ran 64 compiler processes and one linker, with no reused
objects, in 72.195 seconds. Every actual process input and output was read
back against its recorded digest. `COLD_BUILD.tar.xz` contains the build,
stderr and supervisor records. No prior host or cgroup qualification is inherited.

## Actual same-image results

All rows below use the `e302` image. Matching-client bytes stay unchanged.
The final canonical column uses the existing API overlay described below;
its populations were actually rerun after that change.

| Controller or probe | Matching | Final canonical | Live audits per client |
| --- | ---: | ---: | ---: |
| Original retained numerical controller | 160/160 | 160/160 | 0 |
| Retained graph live controller | 160/160 | 160/160 | 1,120 |
| Leaf-gradient mutation and seed release | 40/40 | 40/40 | 200 |
| Real cross-cast/public temporary retirement | 24/24 | 24/24 | 108 |
| Native copy and rejection controller | 53/53 | 53/53 | 375 |
| API argument/shared-helper guards | 39/39 | 39/39 | 117 |
| Mixed source-type cast Owner regression | 104/104 | 104/104 | 888 |

The first four populations compare every observation to their original real
PyTorch 2.10.0+cpu references with identical controller bytes. The two shared
runner controllers also bind `run_live.py`. Reference archives, member hashes
and restoration proofs are preserved in `REFERENCE_CUSTODY.tar.xz`; no fresh
PyTorch process was run here. The 53-case controller retains its native
assertions. The canonical 39-case guards additionally compare observations
to the new matching-client run on the same image.

The 104-case probe covers F32/F64/F16/BF16/C64/C128 sources, complex targets,
ranks 0/1/2/4, direct/two-cast chains, both backward operations, held gradients,
and F64-to-F16 input/output no-grad fill. Each client passes 512 gradient-byte
and 256 forward-byte checks, besides the live and cleanup audits.

## Existing canonical API overlay

The original canonical client lacked `Tensor.add_`: its unchanged 40-case
mutation controller failed 0/40 with `AttributeError`, before issuing a native
add request. The full failure remains in `NATIVE_UNCHANGED_CLIENTS.tar.xz`.

The unchanged `canonical_copy_r50/apply.py` tool supplies the exact matching
`Tensor.copy_`, `Tensor.add_`, `_alpha_binary` and `_alpha_options` implementations.
It changes two canonical files and leaves the other 108 assembly files
byte-identical. Arithmetic and writes still use native commands. No controller
was monkey patched, and no native rebuild was needed for this client overlay.
The actual overlay took 1.171 seconds; its complete index and patch/process
reports are preserved. Every final canonical population in the table was
executed against the resulting client.

## Evidence and reproduction

The evidence directory contains source/model reports, complete indexes and
process records. Both native archives preserve complete traces, reports,
stdout/stderr and supervisor records; every member was read back and hashed.
`NATIVE_SUMMARY.json` identifies each separate population and its exact image,
controller, client bytes and reference.

```sh
python3 -I -S -B tools/current_runtime/complex_seed_alias_source_r51_v1/SOURCE.py \
  --base-assembly /absolute/live-owner/candidate \
  --base-index /absolute/live-owner/STATIC_SOURCE_INDEX.json \
  --output /absolute/fresh-alias-source

python3 -I -S -B tools/current_runtime/canonical_copy_r50/apply.py \
  --assembly /absolute/fresh-alias-source/candidate \
  --output /absolute/fresh-canonical-overlay
```

Build with the original builder and restored compiler/linker, then invoke the
unmodified controllers against that image, each client, fresh output directories
and the corresponding recovered reference JSON. Native source is identical
before/after the canonical overlay.

The earlier 68/160 baseline remains frozen in the Owner package's
`ORIGINAL160_REMAINING_BASELINE.tar.xz`. These results do not transfer to another
image, the original 224/318/3,043 populations, the separate high-rank composition,
or a complete PyTorch rewrite.
