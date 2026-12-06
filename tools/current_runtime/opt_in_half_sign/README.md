# Native F16 and BF16 sign

The HIA kernel implements out-of-place `sign` on wire command `3/18` for F16
and BF16 CPU tensors. It returns positive zero for either signed zero and
for NaNs, and a signed one for other values, including infinities. All
65,536 encodings of each input dtype are covered by the independent observer.
The executable performs the classification and result construction with
integer bit operations; it calls no Python, Torch or host math library.

The kernel uses the existing logical tensor accessors and pointwise output
layout allocator. Valid native descriptors of rank zero through four use
the same loop, including empty tensors and noncontiguous dense permutations.
The public Half `as_strided` constructor remains at its existing boundary;
the layout corpus constructs observable Half layouts through F32 views and
preserve-format dtype conversion. The resulting output has independent
Storage and Version ownership and remains usable after all input handles
are released.

## Executed result

The 2026-12-06 native execution passed **302 cases / 668,094 elements**.
Each dtype includes all 65,536 input words, 44 preserve-cast layout cases,
rank and empty-shape cases, and a 262,144-element tensor at the existing
constructor capacity. All 302 original-parent refusals preserved the whole
owner, and all 302 successful-prefix rollback controls passed. Both actual
allocation-failure/recovery controls, both same-frame chains, stale-token
controls, and six retained Half ReLU/negation/round comparisons passed.
The eleven original locked-oracle provenance conditions all passed.

Two complete cold builds regenerated all sixteen native objects and produced
identical objects and ELF. Source SHA-256 is
`76263d46aec740fb52f6c104b09f03afd49470989d9af743dfa57ec5219a872f`;
ELF SHA-256 is
`dd75778fd8d3307e8e8a7e7831c08a01e83d0271812370fd49f703e7b391a6a4`.
[execution.json](execution.json) binds the actual build receipts, full case
ledger, oracle streams, object identities and resource observations. This
is the standalone Half-sign image; a combined image needs its own run.

## Source and integration

`project.py` checks every reused native dependency and the new HIA source
files against `source-contract.json`. It renames the complete original
`unary` dispatcher to `half_sign_previous_unary` and adds a checked entry
that selects only Half `3/18`. Every other request calls the original
function. The complete source inverse reconstructs the exact parent bytes,
and all unrelated function definitions remain unchanged.

The standalone projection starts from the fixed 858-function source and
produces 861 functions in sixteen compilation units. The callable
`apply_extension(parent)` also supports a combined source when the pinned
native dependencies remain identical. A second application or function-name
collision fails before compilation. Neither projection updates the default
runtime or the full-PyTorch acceptance counts.

## Verification

`qualify.py` executes native requests and compares exact logical/physical
output words, dtype, shape, strides, storage ownership, version, input
immutability, transaction rollback, input release, and final owner cleanup.
The expectations come from the locked independent PyTorch interpreter and a
separate numerical sign calculation using decoded Python floating values.

The matrix includes every 16-bit encoding in each dtype, scalar special
values, SIMD boundary lengths, rank-zero through rank-four tensors, empty
shapes, dense axis permutations, channels-last/singleton layouts, and
preserve casts from offset, gapped, overlapping and zero-stride F32 views.
The latter source geometries are materialized by the existing dtype
conversion; the observer compares the resulting Half descriptor rather
than claiming public arbitrary Half views. The original image must refuse
every new Half sign request without changing its owner. Existing Half
ReLU, negation and round continue to run on both images and match Torch.

Both dtypes independently reach a real OS allocation refusal under a reduced
`RLIMIT_AS`. The entire owner must remain unchanged, and the identical
request must succeed after restoring the resource limit. A same-frame
sign-to-sign chain, stale-handle rejection, and successful-prefix/invalid-
suffix rollback additionally exercise actual protocol and lifetime behavior.

Run the complete two-build qualification with the prepared fixed toolchain:

```sh
python3 -I -S -B tools/current_runtime/opt_in_half_sign/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/torch-env/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-half-sign-run
```

The output must be new and outside the source checkout. On shared constrained
hosts, hold the shared execution lock around this entire command, using the
same lock as other native jobs. The driver does not acquire an inner lock.
It preserves process stdout/stderr and every failed execution. On success,
`ci.json` and `qualification/result.json` bind the actual source, object,
executable and process identities to the complete matrix. Both cold builds
must regenerate all objects and produce identical object and ELF bytes.

This extension supplies CPU forward semantics within the runtime's existing
shape and resource bounds. Half differentiation, other backends, mutation
variants and complete PyTorch declaration/subsystem contracts remain part of
the larger rewrite.
