# Explicit captured-error mode for typed owned SGD

The 2,299-function successor has passed complete-source inversion, a fresh native build (42 units / 43 processes), and the fixed actual-Torch comparison for all 96 captured-error cases. Its source SHA-256 is `ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3`; its native ELF SHA-256 is `89c26eeadfc56d7c0c41b321f5ea43c6bb085a65260c965b8382c1a79f38d61f`. This remains an explicitly scoped successor, separate from the default runtime admission.

The parent is the strict typed-alpha 2,278-function source with SHA-256 `aedf15d0d485c431c109626d98490045dc1634cc181ba2a7f2c1244c7cb1e5ad`, published by `typed_sgd_alpha_checked_v1`. The historical weight-decay 2,275 source, its 216 successful cases, 24 overflow-domain observations, and recorded exception-state differences remain unchanged.

## Executed scope

The maintained [captured-error regression](../../../tests/typed_owned_sgd_captured_v1/) compared 960 tensor/state events and 384 step effects across all 96 fixed cases. It observed 72 captured RuntimeErrors, 76 parameter updates before or during completed steps, 296 None-gradient steps, and 1,512 exact full-Owner rollback controls in 13,206 frames. There were zero raw-value, metadata, or state mismatches. The separate actual collector executed the fixed 2.15.0+cpu wheel and checked all 12,567 official installed members before and after capture; the native comparison process did not import Torch.

Eight additional native-only lifecycle probes (Half/BFloat16, zero/one element, both overflow locations) exercised repeated captured errors, empty-state inventory/publication, old mode-zero refusal, late-frame rollback, gradient clearing, later None steps, optimizer drop, and final reclamation. Their 256 frames and 32 rollback controls passed; these probes do not supply an arithmetic reference.

The initial 2,298 candidate exposed a real publication bug: opcode 76 could describe an empty state mapping, but opcode 77 passed node zero to the old tensor publisher and returned status 1. The successor returns zero without Owner access for that empty publication and delegates every nonzero node to a complete retained publisher. The original failing records and both 2,298 cold builds remain archived. The client error spelling was separately corrected to the actual `c10::Half` / `c10::BFloat16` messages.

The [mode registry](../../protocol_extensions_v1/request-modes.json) and [checker](../../protocol_extensions_v1/check_modes.py) bind the six relevant complete function bodies, old command/publisher aliases, unchanged kind dispatcher, wire contract, and client decoder. They establish source consistency for this mode, not general opcode coverage or runtime qualification.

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

The new step derives complete copies of the existing numerical routines and changes their control-flow calls. The original group planner still creates all required state keys before running that group's numerical loop. On a caught error, newly created momentum buffers in the failing group are released before state writeback. Existing buffers already updated remain observable; completed earlier occurrences and groups retain their updates. The independent 96-case comparison checks this order against captured states from the locked Torch wheel.

## Reproduce the candidate

Once the pinned complete parent is available, generate the HIA files and compose into a fresh output:

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_captured_v1/emit.py
python -I -S -B tools/current_runtime/typed_owned_sgd_captured_v1/derive.py \
  --parent /absolute/path/to/strict-alpha2278/aggregate.hepta \
  --output tools/current_runtime/typed_owned_sgd_captured_v1
python -I -S -B tools/current_runtime/typed_owned_sgd_captured_v1/compose.py \
  --parent /absolute/path/to/strict-alpha2278/aggregate.hepta \
  --output /absolute/path/to/fresh/captured2299/composed
```

The composer requires all generated HIA, checks each derived function's complete inverse, retains the five replaced parent functions as complete aliases, and reconstructs every byte of the parent. It records all declared inputs and rejects producer changes during composition. All declared source and native-build inputs were read again after execution and remained identical.

The inherited scope is CPU Half/BFloat16, dense contiguous offset-zero rank 5–64 tensors, 220/221-owned gradients, original finite F32 momentum, weight decay, and either maximize value. Dampening remains zero; Nesterov, foreach, and fused remain false. Existing ownership, family isolation, finite-domain guards, and old optimizer kinds are retained. This work does not establish full PyTorch compatibility.
