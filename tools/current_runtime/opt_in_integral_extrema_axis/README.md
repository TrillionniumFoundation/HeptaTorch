# Native integral extrema along one axis

This component adds command **131**, implementing `amin` and `amax` on Bool and
I64 tensors for any single valid axis and either `keepdim` setting. It also moves
command 130's product traversal into a shared native HIA function. The old product
component and all frozen runtime sources remain available unchanged.

The numerical implementation consists entirely of `reduce_axis.hepta` and
`command.hepta`. Python projects and checks source, drives native processes, and
asks the independently pinned PyTorch wheel for expected results. It does not
compute runtime reductions.

## Wire contract

Every command is eight little-endian 64-bit words, using the existing framing,
public tensor tokens, and FE same-frame references.

| Word | Command 130 | Command 131 |
| --- | --- | --- |
| 0 | `130` | `131` |
| 1 | Input tensor token | Input tensor token |
| 2 | Signed int64 dimension, encoded as its 64-bit word | Same |
| 3 | `keepdim`: 0 or 1 | Same |
| 4 | 0 | Mode: 0 = `amin`, 1 = `amax` |
| 5–7 | 0 | 0 |

Product returns I64. Extrema preserves the input's Bool or I64 dtype. Each result
has new dense storage and a new version object; inputs are unchanged. Ranks zero
through four, negative axes, scalar dimensions 0 and -1, offsets, overlapping
views, positive strides, and zero strides use the runtime's existing descriptor
and `tget` semantics. For a scalar, `keepdim=True` still returns a scalar.

An empty reduced axis has product identity 1. `amin`/`amax` rejects an empty
reduced axis with status 7, including when another axis also has size zero.
Reducing a nonempty axis while another dimension has size zero produces an empty
result. Invalid dimensions, non-Boolean `keepdim`, unknown extrema modes, nonzero
reserved words, and unsupported dtypes receive status 7. Invalid or released
tokens receive status 1. The existing transaction owner restores every failed
frame, including a successful prefix followed by a rejected suffix. Real
allocation exhaustion receives status 3.

The scope is a single axis. Tuple-axis reductions, explicit output tensors,
floating extrema, alternate accumulation dtypes, and autograd are not provided
by this component.

## Shared native implementation

`opt_in_integral_reduce_axis` accepts internal modes 0 = product, 1 = minimum,
and 2 = maximum. Shape construction, dimension normalization, view traversal,
fresh output allocation, publication, and error handling are shared.

For each output index, the kernel splits the logical position into the product
of dimensions before the selected axis and the product after it. It walks the
selected dimension using that trailing product, then lets `tget` resolve the
actual storage address. It therefore does not assume dense input storage.
Product uses 64-bit wrapping multiplication. Extrema initializes from the first
logical input and compares unsigned words after xor with the sign bit, giving
correct signed I64 order, including both signed limits. Bool words retain their
0/1 encoding and use one-byte output stores.

The projector preserves the prior entry predicate and separately selects opcode
131 by equality. It requires the existing explicit command-130 selector, so
unknown commands between a parent's bound and command 130 keep their original
behavior. It also requires the exact pinned product kernel and dispatcher before
replacing them. Applying it twice is rejected.

## Portable source pins

`source-contract.json` pins both HIA files, the replaced product kernel, the
retained command-130 dispatcher, and the thin product compatibility wrapper. It
records a separate public wire contract for commands 130 and 131 and names the
shared implementation. The projector validates the component hashes and exact
projected function bodies before producing source.

The CLI writes `source-pins.json` next to the manifest. A combined-image
projector can use the same verification directly:

```python
result = extrema_project.project(parent_bytes)
receipt = extrema_project.source_pin_report(parent_bytes, result)
```

These are portable source receipts. Native build, numerical comparison, and
canonical acceptance remain separate evidence.

## Build and qualify

Start with the corrected command-130 product projection. The standalone parent
used in the retained run has SHA-256
`c2f5ac1db0dda21826626cc68aea11d032666585053ab00efab652eb7b1186ce`.

```sh
python3 -I -B tools/current_runtime/opt_in_integral_extrema_axis/project.py \
  --parent-source build/integral-axis-source/runtime.hepta \
  --parent-sha256 c2f5ac1db0dda21826626cc68aea11d032666585053ab00efab652eb7b1186ce \
  --output build/integral-extrema-source

python3 -I -S -B tools/current_runtime/build.py \
  --manifest build/integral-extrema-source/manifest.json \
  --source-root build/integral-extrema-source \
  --compiler "$HEPTA_COMPILER" --linker "$HEPTA_LINKER" \
  --output build/integral-extrema-native

"$PINNED_TORCH_PYTHON" -I -B tools/current_runtime/opt_in_integral_extrema_axis/qualify.py \
  --repository . --candidate build/integral-extrema-native/heptatorch \
  --install-report build/pytorch-install.json \
  --output build/integral-extrema-qualification
```

Use the original product qualifier and resource qualifier on the same candidate
to check the shared traversal's product behavior. The existing
`opt_in_integral_prod_axis/dispatch.py` compares neighboring unknown commands with
the exact canonical 775-function ELF. For a combined image that explicitly adds
some of those neighboring commands, use its appropriate preceding image and
command inventory instead of transferring that standalone dispatch claim.

The original locked PyTorch provenance gate runs unchanged. Version, Git build,
backend, platform, interpreter, direct wheel URL and digest, and pip report
checks must all be true. A different installed wheel cannot substitute for that
oracle.

## Retained native evidence

`validation/integral-axis-extrema/` contains the build receipt, per-command source
pins, all qualification rows, and compressed raw transport records.

| Gate | Executed result |
| --- | --- |
| Native cold build | 780 functions; 15 native units; all compiler/linker pins enforced |
| Extrema matrix | 1,296 scenarios: 1,104 exact results and 192 expected empty-axis refusals |
| Views and empty outputs | 320 view scenarios and 368 successful empty results |
| Refusal/transaction controls | 22; complete owner rollback and identical retry recovery |
| Same-frame references | `amin` → `amax` → `prod`, three fresh results |
| Product replay after refactor | All 648 cases and 21 controls; 6,844 native frames |
| Real resource exhaustion replay | Both Bool-input and I64-input product cases fail with status 3 on attempt 3, restore the full owner, and succeed after limit restoration |
| Neighboring unknown commands | 30 byte-identical responses against the pinned canonical parent |

The extrema matrix executes 12,688 native frames. Comparison includes public
readback and independently observed physical storage, shape, stride, dtype,
storage/version independence, input preservation, and result survival after
releasing inputs. It covers ranks zero through four, every signed axis spelling,
both `keepdim` values, both extrema modes, both dtypes, signed boundaries,
overlap, offsets, broadcast strides, and every position of a zero dimension.

The final source SHA-256 is
`42215e0253783c7051a8b44ed44a18c024b7088092db52bfedf325e5332c70d3`;
the executed ELF SHA-256 is
`1af1d8c749dbbcd5458546ffcb37f603d81bb778de742970be20ad517e19f3d3`.
Projection with the recorded build reproduces all unit source pins. Initial
native compiler refusals from duplicate block argument names are retained with
the successful evidence. They were resolved before any runtime qualification.

These results are scoped to this candidate and these operators. They do not
promote the image to canonical status or establish whole-PyTorch completion.
