# Raw Bool flip differential and ownership gates

This suite tests native HIA opcode 206 against a separately executed actual
Torch 2.15.0+cpu reference. It preserves all **942** opcode-205 input cases and
adds **3,644** cases for the larger raw Bool domain. No original case is removed
or reduced to a smoke selection.

The complete **4,586-case** population has SHA-256
`515f7c140c63a5701ef4a9ef166eb76f8b30d8afb36ddfc3789b2f979a1235ae`.
It contains 4,508 reference successes and 78 duplicate-dimension errors, six
dtypes, ranks 0–6, 8 and 64, 338 retained-view cases, 555 empty inputs, 967 empty
dimension lists and 1,174 cases with negative dimensions.

## Byte and layout coverage

The new cases include all 256 possible uniform Bool bytes through scalar,
horizontal, vertical and transposed copies. Mixed-byte vectors cross lengths
near 8, 16, 32, 64, 96, 128, 256 and 512, through 1,023 elements, with strides
0, 1, 2, 3 and 7. Additional layouts exercise overlap, holes, broadcast, arbitrary
singleton strides, channels-last order, genuine retained views and dimension
63. A fixed integer generator adds 1,024 shape/stride combinations; its state
transition is specified in `cases.py`.

The original six-dtype cases retain their signed-zero, subnormal, infinity and
quiet/signaling-NaN bit patterns. `base_cases.py` is a byte-identical copy of the
original fixture producer, pinned by source SHA and full 942-case population SHA.

`reference.py` records complete actual Storage bytes and constructs each logical
byte sequence from that storage and the actual shape, offset and strides. It
does not call `.contiguous()` merely to inspect Bool data, because that extra
copy could normalize the very bytes being measured. Torch alone executes the
reference `flip`; native HIA runs in separate processes.

## Native checks

`native.py` compares full physical and logical bytes, shape, strides, storage
extent, offset, dtype and version. It checks independent output Tensor, Storage
and Version identities, complete input preservation, survival after source
mutation and release, retained-root lifetime and complete final reclamation.
The full population produces **32,831 request/response frames** and **36,454
whole Owner observations**.

`controls.py` checks malformed headers and payloads, invalid signed dimensions,
wrong-kind and stale handles, no-autograd admission and late-error transaction
rollback. The original opcode 205 continues to refuse noncanonical logical Bool
inputs; 24 explicit checks include rollback after an earlier successful 206
allocation. Twelve raw Bool successes cover three byte-preserving and nine
canonicalizing cases, including unchanged input and independent ownership.

Real allocation controls observe a 20 MiB address-space limit in the actual
native child. All six dtypes fail a large allocation and recover in that same
child. Bool has separate normalization and raw-byte-copy allocation failures and
recoveries, for **seven real failures and seven recoveries** in total. Full raw
physical source witnesses avoid materializing enormous broadcast logical inputs.
The controls produce **340 frames** and **549 whole Owner observations**.

## Run and replay

Every output directory must be new. Use the containing strict collection to
establish complete private interpreter, Torch and dependency custody; the
standalone collector does not establish that custody by itself. The collector
requires `reference.py`, `cases.py` and `base_cases.py` together.

```sh
python -I -S -B tests/rankn_flip_rawbool_v2/native.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --reference /absolute/path/to/strict-reference/flip_rawbool \
  --output /absolute/path/to/native-evidence

python -I -S -B tests/rankn_flip_rawbool_v2/controls.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --output /absolute/path/to/control-evidence

python -I -S -B tests/rankn_flip_rawbool_v2/physical.py \
  --execution /absolute/path/to/native-evidence \
  --build-report /absolute/path/to/native/build.json \
  --reference /absolute/path/to/strict-reference/flip_rawbool \
  --output /absolute/path/to/native-replay

python -I -S -B tests/rankn_flip_rawbool_v2/physical.py \
  --execution /absolute/path/to/control-evidence \
  --build-report /absolute/path/to/native/build.json --controls \
  --output /absolute/path/to/control-replay
```

Each execution retains exact producer sources, the complete raw wire stream,
full Owner bytes in a lossless content-addressed store, child identities and
clean exit/EOF evidence. The replay uses an independent wire encoder/parser,
reads all original frames and every retained Owner block, verifies complete
rollback and read-only observations, and rederives the numerical and ownership
predicates. Those numerical predicates are shared with the original runner;
the replay is not a second Torch oracle and executes neither Torch nor HIA.

These gates establish a finite CPU result for the selected cold image. They add
no general autograd, accelerator or complete PyTorch acceptance claim, and do
not increase whole-declaration, derivative or subsystem completion counters.
