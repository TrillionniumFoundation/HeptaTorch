# Native rank-N flip validation

This suite checks the HIA opcode 205 implementation against a separately
executed actual Torch reference. The native runner never imports Torch or calls
it to produce an output. All reversal, allocation, copy layout and ownership
changes execute in the selected native ELF.

## Finite population

`cases.py` defines 942 deterministic cases across F32, Bool, I64, F64, F16 and
BF16. The population SHA-256 is
`3ea58117ed62460733090379faf2e524f17b73ed1fcb80c69d450655c4b7a5eb`.
The actual Torch 2.15.0+cpu run contains 864 successful copies and 78 duplicate
dimension refusals. It covers ranks 0, 1, 2, 3, 4, 8 and 64, including dimension
63, scalar dimensions 0 and -1, and vector lengths around common copy boundaries.
There are 144 retained-view cases, 60 empty inputs, 186 empty dimension lists and
366 cases with negative dimensions.

The inputs include dense, transposed, permuted, channels-last, hole-strided,
broadcast, overlapping and singleton-stride layouts. Floating-point patterns
include signed zero, subnormal values, infinities and both quiet and signaling
NaNs. Bool inputs in this differential population are canonical zero/one bytes.

For every successful result, `native.py` checks the complete logical and physical
bytes, shape, strides, storage extent, offset, version and identity against the
actual reference. It verifies distinct output Storage and Version objects,
unchanged input, output survival after source mutation and release, and complete
final reclamation. Genuine native retained views release the public root before
flip runs. Each error checks complete committed Owner bytes and pointer rollback.

## Refusals and resource behavior

`controls.py` checks malformed protocol versions, actions, reserved words,
payload positions and lengths; out-of-range, duplicate and extreme signed
dimensions; invalid, stale and wrong-kind handles; and whole-request rollback
after a prior successful output allocation or input release. It tests 35 such
refusal transactions for each of the six dtypes.

Additional controls reject noncanonical logical Bool bytes 2, 127 and 255 for
both an empty dimension list and an actual reversal, while permitting arbitrary
bytes in unread padding. A differentiable legacy F32 tensor is explicitly
refused. These tests describe the admitted domain; they do not establish general
autograd or raw noncanonical Bool compatibility.

Each dtype has a real allocation failure in a native child with an observed
20 MiB address-space limit. Tiny broadcast inputs request an output of 16 to
128 MiB. The complete committed Owner remains unchanged after error 3. A smaller
flip then succeeds in the same child, its full output is checked, and every
object is reclaimed. Physical source witnesses avoid expanding a 16-million
element broadcast input merely to inspect its one-element backing storage.

## Run

Create the reference with the fixed private interpreter and dependency custody
workflow used by the surrounding qualification. The standalone collector checks
the exact Torch version, source identity, case population and output records;
it does not by itself establish wheel or interpreter custody.

```sh
/absolute/path/to/private/python3.12 -I -B \
  tests/rankn_flip_v1/reference.py --output /absolute/path/to/reference

python tests/rankn_flip_v1/native.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --reference /absolute/path/to/reference \
  --output /absolute/path/to/new-native-evidence

python tests/rankn_flip_v1/controls.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --output /absolute/path/to/new-control-evidence
```

All output directories must be new. The selected image is bound to its cold
build receipt and full source bytes. The runner retains the producer sources,
every raw request and response, every complete Owner observation in a lossless
content-addressed store, child identities, and clean process termination and EOF.

## Physical replay

`physical.py` uses the existing independently implemented wire encoder and
response parser to reconstruct every request and read every retained response
and complete Owner. It consumes the entire original population and all stored
Owner blocks, checks all error rollbacks and successful read-only queries, and
rederives the numerical and ownership predicates. The numerical predicates are
shared with the original native runner; this is not a second numerical oracle.
Neither HIA nor Torch is executed during replay.

```sh
python tests/rankn_flip_v1/physical.py \
  --execution /absolute/path/to/native-evidence \
  --build-report /absolute/path/to/native/build.json \
  --reference /absolute/path/to/reference \
  --output /absolute/path/to/new-differential-replay

python tests/rankn_flip_v1/physical.py \
  --execution /absolute/path/to/control-evidence \
  --build-report /absolute/path/to/native/build.json --controls \
  --output /absolute/path/to/new-control-replay
```

The 942-case differential population and the refusal/resource suite are bounded
CPU evidence. They do not close the complete PyTorch declaration, derivative or
subsystem contracts. The global completion counters are unchanged.
