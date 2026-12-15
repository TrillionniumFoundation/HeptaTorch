# Explicit captured-error mode for typed owned SGD

This is an **unexecuted source checkpoint**. The authoring emitter, complete-function derivations, composer, wire contract, and caller decoder are saved here while the execution environment is offline. Generated HIA publication, whole-source admission, native compilation, the independent actual-Torch population, and protocol-registry verification are **PENDING**. The planned successor has 2,298 functions; that census is not yet a measured build result. This package is not a promoted runtime entry point.

The parent is the strict typed-alpha 2,278-function source with SHA-256 `aedf15d0d485c431c109626d98490045dc1634cc181ba2a7f2c1244c7cb1e5ad`, published by `typed_sgd_alpha_checked_v1`. The historical weight-decay 2,275 source, its 216 successful cases, 24 overflow-domain observations, and recorded exception-state differences remain unchanged.

## API

For optimizer kind 3 only, request eight words:

```text
72, optimizer_handle, 1, 0, 0, 0, 0, 0
```

Mode zero keeps the complete inherited atomic step path. The new mode can report a Python optimizer exception while committing the updates and state keys that the optimizer executed before that exception. A later transport failure in the same frame still rolls back the complete frame.

A transport-success response contains a 64-byte payload of eight little-endian unsigned words:

```text
version, outcome, exception_type, error_code,
group_index, local_occurrence_index, dtype, original_F32_coefficient_bits
```

| Result | Transport status | Header value | Payload |
| --- | ---: | ---: | --- |
| Optimizer step succeeded | 0 | 1 | `[1,0,0,0,0,0,0,0]` |
| Captured optimizer RuntimeError | 0 | 0 | Version 1; outcome 1; exception type 1; location and coefficient |
| Protocol or native failure | Nonzero | 0 | Empty; complete frame rollback |

Error code 1 is weight-decay alpha overflow; code 2 is learning-rate alpha overflow. The original F32 coefficient must exceed the strict finite bound of the affected Half or BFloat16 parameter. Neither a rounded-finite cast nor a zero-element tensor bypasses that check. A parameter without a defined gradient is skipped by the unchanged planner.

`client.py` validates the payload and returns a `StepOutcome`. Its `raise_for_error()` raises a real Python `RuntimeError` for the captured optimizer error. It raises a distinct `OptimizerTransportError` for a failed protocol frame. The response's transport status alone must never be counted as a successful optimizer update.

## Observable state and lifetime

The existing state-entry tuple is sufficient; no new optimizer kind or opcode is allocated.

| State | Present flag | Momentum incarnation | Public momentum |
| --- | ---: | ---: | --- |
| Absent key | 0 | 0 | 0 |
| Empty mapping `{}` | 1 | 0 | 0 |
| Real momentum buffer, including zero elements | 1 | Nonzero | May be unpublished |

Opcode 76 exposes this distinction. Opcode 77 returns zero for either absence or an empty mapping; callers use 76 to distinguish them. A retained parameter reference belongs to each canonical state key, including an empty key, and is audited and released on optimizer drop.

The new step copies the complete existing numerical routines and changes their control-flow calls. The original group planner still creates all required state keys before running that group's numerical loop. On a caught error, newly created momentum buffers in the failing group are released before state writeback. Existing buffers already updated remain observable; completed earlier occurrences and groups retain their updates. These are implementation targets awaiting the independent actual-Torch exception population, not claimed equivalence results.

## Reproduce the candidate

Once the pinned complete parent is available, generate the HIA files and compose into a fresh output:

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_captured_v1/emit.py
python -I -S -B tools/current_runtime/typed_owned_sgd_captured_v1/derive.py \
  --parent /absolute/path/to/strict-alpha2278/aggregate.hepta \
  --output tools/current_runtime/typed_owned_sgd_captured_v1
python -I -S -B tools/current_runtime/typed_owned_sgd_captured_v1/compose.py \
  --parent /absolute/path/to/strict-alpha2278/aggregate.hepta \
  --output /absolute/path/to/fresh/captured2298/composed
```

The composer is designed to require all generated HIA, check each derived function's complete inverse, retain the four replaced parent functions as complete aliases, and reconstruct every byte of the parent. It records all declared inputs and rejects producer changes during composition. Until the generated source and those checks are actually executed, this directory is a source checkpoint.

The inherited scope is CPU Half/BFloat16, dense contiguous offset-zero rank 5–64 tensors, 220/221-owned gradients, original finite F32 momentum, weight decay, and either maximize value. Dampening remains zero; Nesterov, foreach, and fused remain false. Existing ownership, family isolation, finite-domain guards, and old optimizer kinds are retained. This work does not establish full PyTorch compatibility.
