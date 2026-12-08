# Native F32 Hardtanh with binary64 bounds

This independent component extends the complete 919-function image with F32
`torch.nn.functional.hardtanh(input, min_val=..., max_val=...)` semantics for
binary64 floating bounds. It provides native HIA forward and first-order
backward for ranks 0–4, including strided, overlapping, singleton, and empty
views admitted by the inherited wire ABI.

The projected runtime contains **927 functions and 17 native objects**. It
keeps all 914 unaffected predecessor function bodies byte-identical, changes
five dispatch/graph hooks, and adds eight functions. The whole-source inverse
recovers the exact 919 predecessor. The descriptor size remains 672 bytes.

## Qualification status

The complete component CI **passed on 2026-12-08**: **3,160 cases**,
**1,784 successful backward cases**, **44 expected backward refusals**,
**288 expected forward refusals**, **564 explicitly retained view-gradient
comparisons**, **74 runtime controls**, and **83 source-only controls**.
Both cold builds have identical complete source, ELF, and all 17 object hashes.

The durable CI process exited 0 with complete, untruncated stdout/stderr.
Its CI report SHA-256 is
`e07901dfe4dec7182b6eaf15f04e3384b7375017c7f2f6086b6a56a754369a4a`;
the complete qualification report SHA-256 is
`d05ea9160d2b73d94decbab6ac98d5f2337bc9919dc498368792b8901f6270da`.

`DESIGN.md` is the earlier design/probe snapshot retained byte-for-byte
because it was a frozen CI input. This README records the completed status.

The component CI is deliberately separate from the repository-wide combined
integration gate. Passing this component does not claim that every inherited
suite has been rerun, that the canonical runtime was replaced, or that the
full PyTorch rewrite is complete.

## Public wire operation

Each command is eight little-endian uint64 words. The operation occupies
command 3 and uses the complete 64-bit selector **65540**.

| Word | Meaning |
| --- | --- |
| 0 | Command `3` |
| 1 | Exact operation selector `65540` |
| 2 | Input tensor handle, including an admitted request-local reference |
| 3 | Lower bound's raw IEEE 754 binary64 word |
| 4 | Upper bound's raw IEEE 754 binary64 word |
| 5–7 | Unused by this operation |

The two parameter words are raw values, even if their low bits resemble a
request-local tensor reference. They are not tensor handles and they are not
packed F32 parameters. For example, default Hardtanh is:

```python
(3, 65540, input_handle, 0xbff0000000000000, 0x3ff0000000000000)
```

Other full operation words retain their predecessor dispatch. In particular,
a nonzero high 32-bit half with low half 65540 is not an alias for the new
operation. Existing selectors 65537 (parameterized LeakyReLU), 65538
(default Hardtanh), 65539 (ReLU6), and ordinary opcode 27 (round) remain
available.

This interface accepts binary64 floating bounds. It does not add a Python
frontend, arbitrary Python scalar objects, exact integers outside binary64
representation, in-place Hardtanh, additional dtypes, higher derivatives,
or GPU execution.

## Bound semantics

The following behavior is taken from the locked executable Torch profile and
verified with native output and gradient bytes.

- The original binary64 `min > max` relation is rejected before F32 conversion.
  This includes bounds that would become equal after rounding to F32.
  Signed zeros compare equal; a NaN operand makes the ordered relation false.
- Finite values strictly beyond the finite F32 range are rejected, including
  values just beyond the maximum that would round back to F32 maximum.
  Infinity is admitted. Other admitted finite bounds use round-to-nearest,
  ties-to-even conversion, including subnormal and signed-zero cases.
- If either bound is NaN, forward fills canonical positive F32 quiet NaN
  (`0x7fc00000`) without first converting the other bound. A NaN plus a finite
  out-of-range bound therefore succeeds in forward and fails during backward,
  including for an empty tensor. The native error rolls back its request.
- Non-NaN bounds apply strict lower/upper comparisons and preserve an input's
  NaN bits and signed-zero bits where the input is selected.
- Backward uses the original saved bounds and saved input. Boundary membership
  follows the locked CPU kernel's predicates. The scalar tail preserves the
  incoming seed when both ordered exclusion comparisons are false, while the
  AVX2 prefix uses the strict inside-interval mask. These differ for NaN inputs
  and NaN bounds and are qualified separately.
- Masked lanes produce positive zero. Selected incoming gradients are copied
  bit-for-bit, including negative zero and signalling/quiet NaN payloads.
- Both ordinary and NaN-filled outputs have version zero in the actual locked
  wheel. Input mutation after forward is refused during backward; mutating the
  final output remains allowed.

Native errors use the inherited wire status vocabulary: invalid parameters or
stale input handle `1`, allocation refusal `3`, unknown complete selector
`4`, saved-version mismatch `6`, and unsupported dtype `7`. The qualifier
also records the corresponding exact Torch exception class/message for
invalid parameter cases; wire status is not a Python exception ABI.

## Graph storage and layout

Graph operation **61** saves the original two binary64 words at descriptor
byte offsets **176 and 184**, corresponding to node words 22 and 23. Existing
graph nodes use those words only under their own operation-specific paths.
The current descriptor ABI and destructor/record handling remain unchanged.

The three graph hooks admit graph 61 as a direct edge, preserve saved-input
version checks, and preserve ownership of fresh gradient contributions.
Fanout, differently parameterized compositions, repeated backward, parent
release, rollback, and getter-owned gradient handles are checked.

Forward reuses the qualified 919 `empty_like` layout helper. Dense tensors
preserve every input stride, including arbitrary singleton strides; empty
tensors preserve valid input strides. Non-dense tensors use the inherited
stable dense-stride inference. Raw element strides are not multiplied by
element width before sorting, so huge singleton strides cannot wrap.

Backward reuses the 919 Hardtanh lane classifier, whose iterator operand order
is incoming gradient first and saved input second. This order matters for
opposing strides and coalescing and must not be replaced with LeakyReLU's
input-first order.

## Fixed native matrix

The required matrix has **3,160 cases**.

| Family | Cases | Successful backward | Refused forward | Refused backward |
| --- | ---: | ---: | ---: | ---: |
| Four parameter groups through all layout, direct, scalar, NaN-lane and seed-layout families | 1,704 | 1,244 | 0 | 0 |
| 40 binary64 pairs × 9 lengths × 2 input families × 2 grad modes | 1,440 | 540 | 288 | 36 |
| Delayed-conversion errors across scalar, empty/huge-stride, gapped/huge-stride and all-singleton views | 16 | 0 | 0 | 8 |
| **Required total** | **3,160** | **1,784** | **288** | **44** |

There are **1,828 backward attempts**, **2,176 direct-leaf cases**, and
**564 successful view-backward cases**. All 564 of those view cases also
explicitly call native retain setter 93 and Torch `retain_grad()`, then compare
the retained view gradient's physical bytes, logical bytes, shape, and strides.
Getter 91 returns an owned gradient tensor, flag 59 verifies retain mode, and
release 41 closes that handle. Root-gradient checks are retained as well.

The four full parameter groups are asymmetric finite bounds, a NaN lower
bound, a signalling NaN upper bound, and a lower bound immediately above an
F32 rounding tie. The 40-pair direct family adds equal/reversed bounds,
signed zeros, infinities, maximum finite bounds, just-out-of-range values,
positive/negative rounding ties, subnormal ties, and both deferred-error
orders. Lengths 8/15/16/17/31/32/33 distinguish vector prefixes from scalar
tails.

The **74 runtime controls** cover preserved operators, exact selector width,
raw parameter words versus input references, forward and backward rollback,
saved versions, repeated backward with independent seed strides, fanout,
composed output mutation, unsupported dtypes, stale handles, **eight real
RLIMIT_AS allocation-refusal/recovery cases**, eight refusal cases on the
unextended 919 predecessor, and final owner counts. Control cases are separate
from the 3,160 numerical/error matrix rows.

The **83 source controls** reject changed or absent pinned dependencies,
changed fixed858/predecessor/candidate bytes, duplicated projection,
incorrect local/repository/kernel pins, unsafe paths and symlinks, and changed
contract metadata. They are explicitly source-only and never credited as
native execution.

## Sources and executable oracle

The executable oracle is the repository-locked CPU wheel
**Torch 2.15.0+cpu**, whose `torch.version.git_version` is
**d0f2af8b66b20da4baa50644c0cd3f887a2eae2e**. The qualifier requires all 11
existing oracle identity checks, AVX2, and one CPU thread.

The repository's separately locked upstream source reference is
**31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457**. These are different source
identifiers. Relevant Hardtanh source spans were inspected at both revisions;
this does not establish whole-tree or wheel-build equivalence. Numerical
expectations come from the verified executable wheel.

Primary implementation references:

- [Functional Hardtanh validation at the executable-wheel revision](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/functional.py)
- [Hardtanh construction and gradient iterator at the locked upstream revision](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/Activation.cpp)
- [CPU scalar/vector Hardtanh backward at the executable-wheel revision](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Activation.cpp)
- [Clamp parameter handling and NaN fill](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorCompare.cpp)
- [CPU clamp kernels](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/TensorCompareKernel.cpp)

`probe_bounds.py` is a 720-case executable-Torch design probe. Its
`OBSERVED_NOT_NATIVE_QUALIFICATION` status is deliberate. A separate
360-case native smoke check established basic word semantics and delayed
empty backward refusal before the full qualification; it does not replace
the complete matrix.

## Reproduce

Use the repository's admitted fixed858 compiler/linker preparation and the
locked Torch installation report. Keep the output outside the checkout.

```bash
python3.12 -I -S -B tools/current_runtime/parameterized_hardtanh_f32/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --oracle-lock /absolute/path/to/oracle.lock \
  --output /absolute/path/to/a-new-parameterized-hardtanh-run
```

CI runs source controls, cold-builds the exact 919 predecessor, independently
cold-builds 927 twice, requires equal complete source/ELF/object hashes, and
runs the complete matrix under the shared oracle lock. It preserves stdout,
stderr, exit statuses, expected byte frames, provenance, input hashes,
protocol transcripts, and failure diagnostics.

The projector exposes `project(fixed858)`, `predecessor(fixed858)`,
`apply_extension(complete919)`, `verify(fixed858, candidate)`, and
`verify_inputs(repository)`. The qualifier exposes
`run(args, source_admission=None)` for a full combined runtime gate while
preserving every numerical and protocol assertion.

## Pinned native identities

| Artifact | SHA-256 |
| --- | --- |
| Fixed858 parent | `6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd` |
| Complete919 predecessor | `04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb` |
| Complete927 projected source | `e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b` |
| Native927 ELF | `7299ce7531770de2691de7aa40212994daa02af86f1c9d02cb51af0bed70602d` |

The named execution is `parameterized-hard-ci-v1`. Its raw artifacts include
the predecessor and two candidate builds, all expected frames, the full
qualification report and cases, protocol transcripts, and all admission and
oracle inputs. Evidence publication and independent inherited-suite replay
are recorded separately; neither changes this component's fixed denominator.
