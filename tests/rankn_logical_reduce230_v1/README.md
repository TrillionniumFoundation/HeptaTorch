# Finite logical230 gate

The runtime is native HIA. These Python programs are external development
producers, transport/ownership observers and evidence readers. The native
runner never imports Torch or interprets HIA.

The fixed population has 489 detached physical recipes and five requires-grad
leaf/view pairs. Its oracle is the repository's complete pinned official
CPU Torch2.15.0 wheel, observed in an isolated CPython3.12 child. All 12567
immutable installed members and every bound producer/wheel input are checked
before and after. Bool and I64 result types are observed directly.

The five grad pairs exercise F32 rank2 through the legacy leaf/as_strided
constructor and F16/BF16 rank5/rank64 through202/211. This is an executable
admission check, not an inference from one dtype to another. The result is
nondifferentiable, while the original leaf/view descriptors, data, Version and
geometry remain byte-identical.

## Run after a fresh complete native build

```sh
python3.12 -I -S -B tests/rankn_logical_reduce230_v1/collect_reference.py \
  --python /absolute/private-reference/bin/python \
  --wheel /absolute/fixed-official-cpu.whl \
  --output /new/logical-reference

python3.12 -I -S -B tests/rankn_logical_reduce230_v1/native.py \
  --build /new/logical2322 \
  --reference /new/logical-reference \
  --output /new/logical-native

python3.12 -I -S -B tests/rankn_logical_reduce230_v1/replay.py \
  --build /new/logical2322 \
  --reference /new/logical-reference \
  --native /new/logical-native \
  --output /new/logical-replay
```

The runner requires the whole cold-build source, admission, manifest, compiled
units, link request and native receipts. Every original native request and every complete response
frame received before a failure is retained. Each refused frame
compares the complete committed Owner pointer, length and bytes. Saved Owners
are content addressed and gzip compressed without deleting the raw evidence
represented by each snapshot. The replay reads every saved Owner and every
transport frame, then compares all 1467 detached and 30 grad-input numerical
results against the retained actual reference.

One-element Bool any/all outputs normalize every nonzero byte to 1. The fixed
upstream copy path uses LoadImpl<bool>, which converts an unsigned byte to bool.
Raw 2/128/255 scalar inputs and their actual outputs are observed directly from
Storage and compared byte for byte. No clone/cast is used in snapshots, because
that would normalize the raw input and could conceal the actual representation. The workflow parses all nine candidate
Python files before building and archives evidence inside a tar.gz with
original executable modes. Its single sequential readback compares full native
member payloads, SHA-256, lengths and modes with their original files.

The input matrix includes floating signed zeros, subnormals, finite values,
infinities and NaN encodings; Bool raw bytes0/1/2/128/255; I64 extrema; empty
offsets beyond the Storage extent; repeated zero-stride addresses; and
singleton strides at signed-I64 maximum. Complete word vectors for Bool,
F16 and BF16 only qualify their aggregate reductions, not every word as an
independent scalar input.

## Original options320 regression on the new image

```sh
python3.12 -I -S -B tests/typed_owned_sgd_options_v1/collect.py \
  --torch-python /absolute/private-reference/bin/python \
  --wheel /absolute/fixed-official-cpu.whl \
  --output /new/options-reference320

python3.12 -I -S -B tests/typed_owned_sgd_options_v1/run.py \
  --binary /new/logical2322/native/heptatorch \
  --reference /new/options-reference320 \
  --output /new/options-native320

python3.12 -I -S -B tests/typed_owned_sgd_options_v1/owner_replay.py \
  --records /new/options-native320 \
  --negative-control /new/options-owner-negative-control \
  --output /new/options-owner-replay.json

python3.12 -I -S -B tests/rankn_logical_reduce230_v1/final_gate.py \
  --build /new/logical2322 \
  --reference /new/logical-reference \
  --native /new/logical-native \
  --replay /new/logical-replay \
  --options-reference /new/options-reference320 \
  --options-native /new/options-native320 \
  --options-replay /new/options-owner-replay.json \
  --output /new/integration-gate.json
```

The unchanged original options320 runner accepts the new build/source receipt.
The original2317-only aggregate verifier is intentionally not reused. The new
final gate requires all 320 original cases, zero reference mismatches, all
recorded Owner snapshots, a fresh supervised reference and the identical2322
native image hash.

No case limit or success fallback is provided. Failed native sessions preserve
their recorded inputs, response frames, observed Owners and traceback. Initial
publication is source only; none of these source files is an execution report.

Typed grad leaves and views are reclaimed through existing opcode211/action4. Detached outputs and the legacy F32 pair retain opcode147/action5. Preflight reverses only those cleanup selections and requires the complete original producer SHA-256, so all numerical and graph/Owner predicates are preserved byte-for-byte.
