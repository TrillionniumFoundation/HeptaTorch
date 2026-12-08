# Native F32 LeakyReLU

This component adds a native HIA implementation of F32 LeakyReLU and its first
reverse derivative to the complete 898-function direct-view runtime. The result
has 906 functions and 17 native objects. The runtime performs the arithmetic,
strided reads, allocations, graph recording and backward propagation itself.
Python drives the build and an independent, locked PyTorch observer.

## Wire interface and scope

Use unary command `3` with this 64-bit operation word:

```text
(negative_slope_f32_bits << 32) | 65537
```

The low 32 bits, `65537` (`0x00010001`), reserve an explicit extension selector.
The high 32 bits contain an IEEE binary32 negative-slope parameter. The default
PyTorch slope `0.01` is encoded as `0x3c23d70a00010001`.

Existing unary operation `27` remains **round** and follows the complete
predecessor dispatch chain. Every operation whose low word differs from
`65537` delegates to the preserved dispatcher with its original full 64-bit
operation word.

| Property | Implemented behavior |
| --- | --- |
| Data type | F32 |
| Layout | Ranks 0–4; dense, permuted, offset, gapped, overlapping and broadcast views |
| Slope | Finite F32 values, including positive/negative zero and negative slopes |
| Output | Fresh storage and version owner; TensorIterator-style output strides |
| Forward | `x > 0 ? x : x * negative_slope` |
| First backward | `x > 0 ? incoming : incoming * negative_slope`, including the locked AVX2 NaN behavior |
| Saved state | Original input and its version; slope stored in the output descriptor |
| Graph operation | `58` |
| Unsupported input type or nonfinite slope | Status `7`, with transaction rollback |
| Invalid or stale public handle | Status `1` |
| Mutated saved input | Backward status `6`, with transaction rollback |
| Allocation refusal | Status `3`, with unchanged owner state and a recoverable identical request |

This extension does not add Half/BFloat16/F64 LeakyReLU, in-place LeakyReLU,
second derivatives, a Python `nn.Module` facade, or accelerator execution. Its
qualification is a finite F32 corpus; it is not an exhaustive census of all
binary32 values and slope pairs. It does not establish completion of the full
PyTorch rewrite or rerun the inherited 27 qualification groups by itself. The
shared native-extension integration runs those inherited groups on the combined
image.

## Why backward tracks the vector path

The locked PyTorch CPU implementation has different scalar and vector expressions
for the positive-input branch of LeakyReLU backward. The scalar expression
returns the incoming gradient directly. The AVX2 expression selects a multiplier
of one and multiplies the incoming gradient. For a signalling NaN gradient,
that multiplication sets the quiet bit while retaining its payload. See the
[locked upstream CPU activation implementation](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/cpu/Activation.cpp).

`native_leaky_relu_vector_lane` reproduces the relevant iteration order and
coalesced inner extent using the saved input strides and incoming-gradient
strides. It distinguishes the 16-element AVX2 vector prefix from scalar tails.
The arithmetic helper preserves NaN signs/payloads and the x86 invalid-product
NaN result explicitly, because the older generic `mulf` helper canonicalizes
NaNs. No Torch or host-math call participates in native execution.

Saving the input is necessary when a negative slope changes the sign of a
negative input. Reconstructing the derivative from the output sign would be
incorrect. The saved-input version also makes mutation rejection match the
reference while allowing mutation of the public output.

## Nonoverlapping view backward

The initial large allocation-recovery control exposed an inherited performance
problem in `as_strided` backward. The old view-gradient reducer scanned every
view element for every parent element. For the retained test, that meant
16,259 parent elements times 8,192 view elements, or 133,193,728 inner visits.
The original 898 runtime with `neg` and the first LeakyReLU implementation both
remained CPU-bound in a diagnostic run; the full LeakyReLU control exceeded its
existing 120-second deadline. A direct 8,192-element LeakyReLU backward passed,
which isolated the problem to the inherited view reducer.

The new wrapper uses the predecessor's conservative nonoverlap check. For a
view proven not to overlap, `native_nonoverlap_view_index` maps a physical
address to its unique logical index using at most four dimensions. It checks
the storage offset, sorts nonsingleton axes by decreasing stride, decodes
coordinates and rejects holes or addresses outside the view. The matching
contribution still comes from the original `to_sum_value0` helper, preserving
its NaN and signed-zero behavior. Views that might overlap use the complete
original reducer, preserved byte-for-byte under a new name.

The optimization leaves the 8,192-element test and the 120-second transport
deadline unchanged. Its independent review also checks 42,770 geometries and
248,221 physical addresses, plus 144 actual old/new/Torch gradient comparisons
covering NaN payloads, signed zeros, infinities, subnormals and overlap fallback.

## Source preservation

`project.py` first reproduces the exact complete 898-function predecessor from
the pinned fixed858 source. The source contract checks six direct build and
projection inputs, nine repository inputs used by the wire, memory observer
and oracle, six HIA kernel files and 25 predecessor function bodies.
The complete predecessor and candidate SHA-256 values are also fixed.

The only changed predecessor function names are `unary`, `partial_apply_node`,
`record_body`, `gradient_direct`, `to_original_incoming_describe`, and
`dview_output_value`. All 892
other predecessor function bodies remain byte-identical. The two dispatchers
are retained under new names, together with the complete original view-gradient
reducer. A whole-source inverse recovers every original
byte in the original definition order; function counts alone are insufficient
for admission.

`source_controls.py` requires 80 refusals for missing or modified dependencies,
changed fixed input, duplicate dispatch, an already-projected source, appended
bytes, wrong kernel hashes, wrong executed-input hashes, unsafe relative paths and
symlinked input files or directories. These are source
admission checks, not native execution claims.

## Executable qualification

Run the complete standalone qualification with an already prepared fixed
toolchain and the locked Torch virtual environment:

```sh
python3 -I -S -B tools/current_runtime/leaky_relu_f32/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-leaky-output
```

The output must be new and outside the checkout. The interpreter path is kept
as supplied so a virtual environment is not accidentally replaced by its
underlying system interpreter. The CI driver pins AVX2 and one thread, retains
child stdout/stderr, and emits failure evidence rather than a success report
when any stage fails.

The standalone CI requires:

- One complete 898-function predecessor build and two identical cold builds of
  all 906 candidate functions, including all 17 object identities and the ELF.
- All 11 locked Torch provenance checks.
- 1,940 strided-view cases across 97 geometries, ten slopes and both grad modes.
- 280 direct-leaf cases around vector boundaries, including empty and scalar
  tensors; these bypass view-gradient scattering so it cannot hide signed-zero
  or signalling-NaN differences.
- Exact physical bytes, logical bytes, shape, strides, storage ownership and
  unchanged input checks for all 2,220 cases; 1,110 exact first-backward results.
- Four preserved opcode-27 round controls: F32 with/without AD, F16 and BFloat16.
- Saved-input version rejection, released input views, independently strided
  seeds, repeated backward accumulation, fan-out, composed LeakyReLU nodes and
  mutation of the output.
- Five unsupported dtype refusals, four nonfinite-slope refusals, a stale-handle
  refusal, and transaction rollback after successful prefixes.
- Two actual child-process allocation failures, one in each grad mode, followed
  by recovery of the identical request and a backward check after AD recovery.
- Twenty actual refusals of the new extension selector by the 898 predecessor.
- Terminal descriptor and owner counts after every case and control session.

The observer records expected-byte artifacts and complete native wire
transcripts. `run(args, source_admission=None)` exposes the same observation
matrix to the combined-image driver. The callback may replace only complete
source admission; the numerical, ownership, mutation and refusal assertions
remain unchanged.

## Retained failures during development

The first implementation returned a signalling NaN unchanged in an AVX2
positive-input backward lane. Its exact-byte test failed and motivated the
native lane helper. A later integration review identified a wire collision:
the first selector choice, `27`, was already round. A native negative control
reproduced wrong F32 round results and a refused F16 round request on that old
image. Those runs are failed development evidence. The extension selector is
now `65537`, and the preserved-round controls are mandatory.

The subsequent 8,192-element recovery test also retained a real 120-second
backward timeout. The fix changes the native view algorithm and preserves the
original matrix, allocation-failure requests, tensor dimensions and deadline.
An observer correction separately replaced a nonexistent `dtype` metadata
field with public command `96` and corrected the old unknown-operation status
expectation to `4`; those original failures and their native transcripts remain
part of the development evidence.

## Observed result on 2026-12-08

The complete standalone CI passed with 906 functions and 17 native objects.
Both cold builds produced source SHA-256
`975b4b88a0bd6c4717df8888686a1404694b46965b194604e727da45c0038e92` and
ELF SHA-256
`535798ce77626888a6a3c24fa54263d23db261e366429058a66b95c540df4143`.

The [execution receipt](evidence/native-execution-20261208/receipt.json),
[CI report](evidence/native-execution-20261208/ci.json), and
[qualification report](evidence/native-execution-20261208/qualification.json)
record all 2,220 matrix cases, 1,110 backwards, 45 runtime controls, 80 source
controls, and 11 oracle identity checks. Both actual allocation refusals were
followed by successful identical requests. The 8,192-element gapped-view
backward after AD allocation recovery passed under the unchanged 120-second
transport deadline. The 20 predecessor refusals and four original opcode-27
round controls also passed.

The geometric proof is separately labeled
[geometry-only](evidence/native-execution-20261208/view-geometry-check.json);
its 42,770-layout count is not a native execution count. The additional
[144-case comparison](evidence/native-execution-20261208/view-ieee-comparison.json)
did execute both old and new native images and the locked Torch oracle, with
bit-identical gradients in every case.

The observer used Torch `2.15.0+cpu`, build commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one thread. The
[oracle lock](../../../compatibility/pytorch-oracle-lock.json) separately
records the source-equivalence evidence for the release inventory commit.
The [retained development failures](evidence/failed-development/README.md)
include the initial NaN mismatch, opcode collision, observer errors and the
original large-view timeout. The inherited 27 groups still require execution
on the combined image; this standalone receipt makes no claim that they ran.
