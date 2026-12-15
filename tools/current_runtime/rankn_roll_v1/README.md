# Native rank-N Tensor.roll, opcode 228

This module adds a HIA-native CPU roll copy to the exact 2102-function runtime.
The complete result has 2122 functions: nineteen new helpers and a saved copy
of the parent dispatcher. Every other inherited function remains byte-for-byte
identical, and composition proves a complete inverse back to the fixed parent.
Python authors source, builds, transports test requests and reads evidence; it
never computes values on behalf of the executing Tensor runtime.

The fixed parent source SHA-256 is
`ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae`.
The source and native build are candidates within the declared scope. Neither
parent qualification nor completion of the PyTorch rewrite is inherited.

## Implemented behavior

Roll accepts the six existing CPU dtype IDs: F32, Bool, I64, F64, F16 and BF16.
It accepts admitted no-AD input descriptors of rank 0 through 64, including
noncontiguous, overlapping and zero-stride storage with nonzero offsets.

An explicit dimension call creates an independent copy. Negative dimensions
wrap, repeated dimensions execute sequentially, and each intermediate copy is
released after its successor is created. Empty input preserves the original
strides and returns an independent zero-byte Storage before individual
dimension validation, as in the fixed CPU source. Scalars accept flattening
and reject all explicit dimensions.

An empty dimension list with one shift follows the flatten route. The result
is a real view of a newly copied rank-1 root. That internal root has no public
reference, owns its independent Storage and Version, and remains retained
until the result is released. It shares neither data nor Version with the
original input. Empty rank-1 flattening preserves the original stride; other
flatten results use the source-defined contiguous view geometry.

Nonempty explicit roll chooses standard contiguous, channels-last or
channels-last-3d output strides using the two actual narrow-slice metadata
sets and the fixed `cat` memory-format rules. Raw floating-point and integer
bits are copied without arithmetic, preserving signed zero and NaN payloads.
Bool copying distinguishes the fixed CPU dimension-zero memcpy route from
the ordinary normalizing Bool copy route. These path-sensitive Bool
predictions remain analytic until the independent actual collector runs.

Gradient-bearing sources or retained roots are refused explicitly before
descriptor processing. This implementation does not silently detach them.
See [PROTOCOL.md](PROTOCOL.md) for the complete wire, layout, failure and
ownership contract.

## Declared limits

Each argument list has at most 64 entries. Dimensions have the inherited
262144 bound. Aggregate copy work, the logical element count multiplied by the
number of shifts, is at most 16777216. The intermediate flattened rank-1 root
has at most 262144 elements. Constructed strides must fit signed 64-bit values.

The fixed CPU source evaluates `(size - shift) % size` with signed 64-bit
intermediates. This module explicitly refuses calls where a negative shift
would overflow that subtraction. It does not substitute a mathematical
modulus for a compiled undefined-arithmetic case, and it does not claim that
Torch rejects those inputs. Empty inputs never perform the subtraction and
accept `INT64_MIN` shifts when cardinality is otherwise valid. The collector
records literal Torch outcomes separately from native profile refusals.

Actual allocation failure returns status 3. Invalid arguments, unsupported AD
and native profile restrictions return status 7. Invalid or stale public
handles return status 1. Failure publishes no partial result and restores the
complete committed Owner, including its pointer. The suite exercises real
allocation failure under an observed child address-space limit and then a
successful small copy in the same process.

## Fixed upstream source

The reference source is PyTorch commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, corresponding to the repository's
fixed official Torch 2.15.0+cpu oracle.

The seven whole files in `upstream/` cover `roll`, `roll_common`, dimension
wrapping, Tensor size/view metadata, channels-last suggestion and CPU Bool
copying. `upstream/sources.json` records original repository paths, Git blob
identities, byte lengths and SHA-256 values. Composition validates every whole
blob and the retained upstream LICENSE. It also pins the complete `cat` source
already present at `rankn_unfold_v1/upstream/TensorShape.cpp`.

The original BSD-style upstream license is retained. No fetched source file
is silently edited or replaced by an excerpt.

## Reproduce the source and native build

Run from the repository root with an unused output directory:

```sh
python3 -I -S -B tools/current_runtime/rankn_roll_v1/compose.py \
  --parent build/unfold227-native2102-v1/composed/aggregate.hepta \
  --output build/roll228-source-new

python3 -I -S -B tools/current_runtime/rankn_roll_v1/build.py \
  --parent build/unfold227-native2102-v1/composed/aggregate.hepta \
  --compiler build/reused-pinned-tools/stack-module-compiler \
  --linker build/reused-pinned-tools/generator-session-linker32 \
  --output build/roll228-native-new
```

`author.py` contains readable source templates and writes explicit `.hepta`
files. The composer verifies those persisted files against every generated
body, their global SSA names, direct-call resolution, block argument bound,
exact file/function inventories and whole-parent inverse. The cold-build
helper verifies pinned partition/build tools and all input bytes before and
after building every object afresh.

## Frozen population and execution

The fixed population contains 4602 input recipes and has SHA-256
`c254082feb64c23ca68264249eb4f7ab8caa490c9242244441f18d45d12288be`.
It covers all six dtypes and ranks 0, 1, 2, 3, 4, 5, 8, 32 and 64, with dense,
transposed, gapped, overlapping, broadcast, channels-last, empty and scalar
layouts. All axes are selected for ranks through 5; first, middle and last
axes are selected for higher ranks. This bounded population does not enumerate
every rank, shape or API contract.

The fixed-source analytic census is 3060 successful results, 894 ordinary
argument refusals and 648 separate signed-subtraction-overflow profile
refusals. The latter are never counted as observed Torch errors. The suite
checks complete metadata and raw logical/physical data, independent Storage
and Version, input mutation, complete input release, stale-handle refusal,
output mutation, the hidden flatten root and final zero live Tensor/resource
population. Each failed frame compares complete Owner bytes and pointer.

```sh
python3 -I -S -B tests/rankn_roll_v1/native.py \
  --runtime build/roll228-native-new/native/heptatorch \
  --build-report build/roll228-native-new/native/build.json \
  --output build/roll228-native-tests-new
```

`--limit N` is an explicitly labeled diagnostic prefix. It skips the complete
control and allocation groups and cannot produce a full-population pass.
Every report binds the actual ELF, complete native source, complete build
receipt and exact producer inputs. The runner also accepts later composed
images that preserve all complete roll helper bodies, but makes no claim
about unexecuted inherited operators in those images.

## Independent actual Torch comparison

The collector is separate from the analytic model and native implementation.
It requires the exact original CPU wheel, Linux x86-64 CPython 3.12, isolated
Python, the fixed version and Git identity, AVX2 and one-thread execution.
It verifies all 12567 immutable installed members against the original wheel
anchor before and after execution and retains actual libtorch mappings.
It observes actual roll results, raw bytes, geometry, mutation and lifetime.

```sh
/path/to/pinned/python -I -B tests/rankn_roll_v1/reference.py \
  --wheel /path/to/original-torch-cpu.whl \
  --output build/roll228-actual-reference-new

python3 -I -S -B tests/rankn_roll_v1/native.py \
  --runtime build/roll228-native-new/native/heptatorch \
  --build-report build/roll228-native-new/native/build.json \
  --reference build/roll228-actual-reference-new \
  --output build/roll228-actual-native-new
```

`reference_rows.py` requires all 4602 original observations, whole producer
source identities, all original custody artifacts and exact input ordering.
It preserves actual success/error outcomes for the 648 out-of-profile cases
while requiring their explicit native refusal. The 3954 accepted-domain
comparisons use observed Torch results and errors. The local analytic
receipt does not stand in for this actual execution.

See `reports/verification.json` for recorded local build and execution
identities and the explicit status of pending evidence.
