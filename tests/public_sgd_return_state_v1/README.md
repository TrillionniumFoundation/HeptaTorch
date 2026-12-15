# Public SGD: return the actual owned state

## Current strict reader: v4

Use [local_five_v4](local_five_v4/) for the corrected bounded-record reader. It contains all 67 source leaves; only the two trailing-comma guards and the two corresponding frozen-reader hash assignments differ from v3. Both original malformed fixtures are now rejected. The complete 54,764,065-byte original first case still serializes byte for byte, with the same 6,096 frames / 12,914 Owner rows and compressed journal.

[The complete v4 repair and actual checks](../../evidence/public-sgd-stream-json-v4/README.md) preserve the old source, both failures and all original tool receipts. The expanded lifecycle-reference schema and complete default-three formal execution remain open. The v3 section below documents the frozen original diagnostic and its historical findings.

This separate consumer uses the existing native owned-state API 71/72/76/77. The Python binding does not implement optimizer arithmetic. Each call retains the original explicit zero-state Tensor, its aliases and Saved observations, and returns the real new optimizer state. Later steps retain that returned Tensor/UID. Cleanup releases only the current step's tracked transient public references; the old state, parameter, returned state and external aliases remain independently observed.

The frozen diagnostic source is in [local_five_v3](local_five_v3/). The complete native and pure records, original failures, independent fixed-wheel numerical comparison, full source derivation, and independent reviews are in [the evidence directory](../../evidence/public-sgd-return-state-v3/README.md).

## Completed finite observations

| Case | Steps | Native frames | Complete Owner observations |
| --- | ---: | ---: | ---: |
| Momentum | 64 | 6,096 | 12,914 |
| Dampening | 64 | 6,096 | 12,914 |
| Nesterov | 64 | 6,096 | 12,914 |
| Momentum and weight decay | 64 | 6,096 | 12,914 |
| 300-prefix state across capacity growth | 32 | 3,395 | 7,758 |
| Total | 288 | 27,779 | 59,414 |

The first four native cases are the original completed runs. The first attempt at the fifth case ended with exit 137 and remains preserved. A separate bounded-record fifth execution completed all 32 steps. The cause of exit 137 is not established. All five complete cases passed pure replay; every case reclaimed all eight tables.

A real fixed-wheel PyTorch comparison checked 3,736 queries and 10,632 values with zero failed queries and zero allowed Version exceptions. The largest observed absolute error was 9.5367431640625e-7. This comparison used the complete original 3,401,363-byte reference observations and the unchanged original comparison function. It did not rerun the reference optimizer schedules.

## Frozen inputs and entry points

The existing diagnostic ELF is exactly 7,864,320 bytes with SHA-256 061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14. The complete original reference observations have SHA-256 27aef9bc42178addbe119b38e7a94d987f926c1f7061b714c1265b52c3a4ddce. This diagnostic does not claim a new cold build.

[run_one_bounded.py](local_five_v3/run_one_bounded.py) requires those exact explicit inputs, the complete source package at local_five_v3/repository/tests/public_sgd_owned_state_v1, an original record directory for pure replay, and a fresh output directory. Its flags are --phase native|pure, --index 1..5, --package, --binary, --reference, --directory and --output. Its original isolated-Python and immutable-input checks remain enabled.

The 67-source package preserves all original helpers and all ten parent JSON/README inputs. [derive_default_consumers.py](local_five_v3/derive_default_consumers.py) reproduces a separate default-three consumer source and its complete inverse. The original 267 other consumer functions, random-input generation order and full numerical comparison block remain unchanged. The complete three-consumer execution and its formal archive integration are not qualified by this commit. The later original batch 64866 remains UNKNOWN after its process and temporary directory became unavailable.

## Open integration findings

The independent review reproduced two findings in this frozen version:

1. stream_inputs.py accepts a closing object/array delimiter immediately after a comma. Two complete invalid JSON fixtures demonstrate this difference from json.loads. The fixed canonical recorded inputs reviewed here are valid and retain identical bytes and meaning. A strict-reader successor is required before claiming equivalent JSON acceptance.
2. The new reference_schedule5.py adds state_lifecycle_before_reset and state_lifecycle_after_reset. The original observations.py requires the exact older eight-field step schema and rejects those expanded observations. A separately versioned contract and complete reader must retain and validate both lifecycle fields before formal integration.

The new official lifecycle observer has not been admitted or executed in this path. The local fixed-wheel installation has a local direct_url, distinct from the original official-download provenance. The original eleven private-environment conditions therefore remain unqualified. The old explicit-state wire 25/33 path and historical 283 gap remain open. No original UNKNOWN task was replayed or cancelled.

Default application qualification remains 800 functions / 15 units. Complete PyTorch contracts remain 0/2,590 native declarations, 0/688 derivative declarations, and 0/17 system requirements.
