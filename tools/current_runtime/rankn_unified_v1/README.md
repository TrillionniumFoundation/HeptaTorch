# One native image for the float1660 and closure1524 lines

This module composes the complete fixed float1660 and closure1524 HIA sources
into **1,839 functions in 34 native compilation units**. It shares the existing
Owner/Storage core and exposes both families through one native dispatcher.

The fixed source is `07789d9abdd9c02b3b7d71053004fcb811d9192828d96f8a1590e544bd6f3c64`
(5,817,895 bytes). The fixed x86-64 ELF is
`32dbd728079a6211b697403b275d0652339115e88db1de0a13cbc0683fce0048`
(7,229,440 bytes).

## Parent and conflict resolution

| Complete input | Functions | SHA-256 |
| --- | ---: | --- |
| float / half unary | 1,660 | `6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904` |
| closure / strict leaf / where | 1,524 | `9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807` |
| common rank-N geometry base | 1,347 | `b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94` |

The two descendants share 1,399 function names. Nineteen common-name bodies
differ. Directly taking the union would lose either the genuine view/empty
repairs or the strict leaf and alias audit behavior.

The composer retains 1,652 float-parent bodies byte-for-byte. Seven shared
audit/alias bodies come from the closure source, with only calls to closure
private functions renamed. It preserves the float geometry, empty tensor,
copy and query repairs. All 177 closure functions added after the common base,
plus its removed-in-float `rankn_copy_within_owner` helper, receive the
`u1524_` namespace. This includes the incompatible private fill and I64 layout
helpers. The complete float dispatcher is retained as the fallback.

The composer checks every same-name difference, performs complete source
inverses to **both parents and the common base**, and writes the required
before-context functions under `composed/inverse`. It fails on a changed
parent byte or an unclassified common-name change.

## Public opcode allocation

Existing float-parent routes 147–182 retain their values. Slots 183–189 are
reserved for separate Half arithmetic, clone, and ReLU additions; those
additions are not included in this 1,839-function profile.

| Closure parent opcode | Unified opcode | Operation |
| ---: | ---: | --- |
| 152 | 190 | I64 dimension-list reductions |
| 153 | 191 | I64 argmin / argmax |
| 154 | 192 | I64 dimension product |
| 155 | 193 | I64 cumsum |
| 156 | 194 | I64 cumprod |
| 157 | 195 | I64 cumulative extrema and indices |
| 158 | 196 | I64 count_nonzero |
| 159 | 197 | I64 nonzero |
| 160 | 198 | masked_select |
| 161 | 199 | masked_scatter |
| 162 | 200 | where |
| 163 | 201 | strict-leaf-aware fill |
| 164 | 202 | strict leaf and detached alias management |

The native command layout and action numbers of each closure operation remain
unchanged. The dispatcher and each response emitter use the new public opcode.

## Cold build

Use the pinned compiler and the explicitly extended native linker from
`tools/current_runtime/linker_input32_v1`. The compiler remains unchanged.
This image's complete linker request is **9,025,076 bytes**, exceeding the old
8,388,608-byte input limit by 636,468 bytes. The new builder pins the 32 MiB
input capacity; the application stack and per-object limits remain unchanged.

The complete float parent can be regenerated from tracked repository sources:

```sh
python3 -I -S -B tools/current_runtime/rankn_half_unary_v1/compose.py \
  --output /absolute/path/to/rebuilt-float1660
```

Use the resulting `aggregate.hepta` as `--float-source`. The closure input is
the complete `runtime-inactive.hepta` blob from commit
`a344a305da3480344ab3e10adb5d436da65cc476`, imported under its original path.
This imports that source only and makes no claim of a whole-branch merge.

Run from the repository root, supplying complete parent HIA files:

```sh
python3 -I -S -B tools/current_runtime/rankn_unified_v1/build.py \
  --float-source /absolute/path/to/float1660.hepta \
  --closure-source /absolute/path/to/closure1524.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker32 \
  --output /absolute/path/to/unified-cold1
```

The closure input defaults to
`tools/current_runtime/tensor_unified_leaf_where1524_v1/runtime-inactive.hepta`.
The common base defaults to
`tools/current_runtime/tensor_rankn_geometry_v1/aggregate.hepta`.
Use `--check-only` without native tools to admit source and partitions only.

Every build constructs a fresh source tree, compiles every object and links the
complete image. It rechecks all input identities and the exact output image.
It does not execute a previous native runtime, a Python tensor implementation,
or Torch.

## Complete retained build reader and native coexistence

`check_build.py` loads the complete original arithmetic build reader under its
fixed digest. It adapts only the production profile, builder identity and new
linker identity/input capacity. The original source/body/object/stream/process/
stack/physical-file predicates execute unchanged.

```sh
python3 -I -S -B tools/current_runtime/rankn_unified_v1/check_build.py \
  --build-report /absolute/path/to/unified-cold1/native/build.json \
  --binary /absolute/path/to/unified-cold1/native/heptatorch \
  --output /absolute/path/to/unified-cold1/build-binding.json

python3 -I -S -B tools/current_runtime/rankn_unified_v1/smoke.py \
  --binary /absolute/path/to/unified-cold1/native/heptatorch \
  --build-report /absolute/path/to/unified-cold1/native/build.json \
  --source-admission /absolute/path/to/unified-cold1/composed/source-admission.json \
  --output /absolute/path/to/unified-cold1/coexistence
```

The finite smoke uses exact small mathematical examples at ranks 2 and 6:
float arithmetic; all thirteen closure routes; integer reduction/scan/indexing;
masking; float inputs through closure where and its output through float
multiplication; strict leaf enable, rejected fill and no_grad fill; invalid
version rollback; and complete owner reclamation. The original wire transport
retains request/response streams, observes Owner bytes, and checks child
termination. The smoke requires the complete original build reader before
executing the actual admitted ELF.

To verify two actual cold builds, repeat `build.py` with a fresh output path,
then invoke:

```sh
python3 -I -S -B tools/current_runtime/rankn_unified_v1/check_build.py \
  --first /absolute/path/to/unified-cold1/native \
  --second /absolute/path/to/unified-cold2/native \
  --output /absolute/path/to/cold-pair.json
```

A copied receipt cannot satisfy this two-build check.

## Qualification boundary

Source inverses and a successful native build do not transfer either parent's
test qualification to the combined runtime. The finite coexistence smoke
uses independent exact examples, not a pinned Torch oracle. It does not
establish every dtype, rank, shape, stride, empty/NaN case, allocation failure,
alias lifecycle, or all previously qualified operator families. The profile
therefore keeps `runtime_qualified` and `full_pytorch_rewrite_complete` false.

Full acceptance needs the original suites run against the new image with an
explicit new source/build binding, plus the later Half, clone and ReLU layers.
The dispatcher reservation prevents collision with those layers; it does not
make them present automatically.

