# Native 1952 integration: completed work and remaining acceptance

This increment adds three HIA numerical VJP routes to the fixed 1923 source. The current source is committed; full PyTorch replacement remains **HOLD**.

## Native implementation

| Opcode | Implemented numerical scope | Explicit boundary |
| --- | --- | --- |
| 208 | Positive-stride overlapping output views, typed scatter accumulation, canonical input base | Zero-stride output reduction and noncanonical input bases remain outside this route |
| 209 | Non-overlapping arbitrary base geometry, gaps, permutations, singleton strides, and projection of view contributions outside the visible input | Overlapping input or output remains outside this route |
| 210 | Input multiplicity division for at most 256 input elements and at most 4096 non-overlapping view elements | Larger populations and overlapping output reduction remain outside this route |

These routes return explicit materialized numerical gradients. They do not install automatic graph history or bind a gradient to a differentiable leaf.

## Completed executions observed before the second host interruption

- Two fresh builds produced 1952 functions in 36 compilation units.
- All 114 native artifact pairs were compared byte for byte. Build receipts and manifests were separately bound; path/timing JSON was not treated as reproducible content.
- Complete source SHA256: `458ba1a03ea22cc7f81da031feb2281f609d61f9054de9238b598521548e7fbb`.
- Native ELF SHA256: `62a2243d9ffa77859536603417c6a1c69938a130b1749849aa849f6832cde97b`.
- Complete private Torch 2.15.0+cpu collection verified 12,567 immutable wheel members and 17,544 installation files before and after executing unchanged staged producers.
- All 7,646 actual-autograd reference rows were collected: 2,334 for 208; 2,860 for 209; 2,452 for 210.
- The standalone 1931 image completed the full 209 suite: 2,836 supported successes, 24 declared refusals, 262,144 exhaustive Half/BF16 input words, and retained-root controls.
- The 1952 source ancestry admission and inherited decimal parser/control gate completed, including the original 13,206 valid calls, 272 invalid-integer refusals, 12 format refusals and complete physical replay. Their temporary receipts require recovery or a fresh hosted run.

The small cold-build and private-collection receipts are committed beside this document. Complete raw execution archives were **not** successfully published before the second disconnection. A first local archive attempt exhausted the shared disk; the second archive existed temporarily, but its upload was interrupted. These receipts are not a substitute for independently replayable raw artifacts.

## Current combined-image acceptance

| Gate | Current status |
| --- | --- |
| Fresh 1952 cold-build pair | PASS observed; committed receipts |
| Fresh complete private reference collection | PASS observed; committed receipt |
| 208 on exact 1952 image | HOLD: host disconnected; last inspected case 1379, no complete PASS |
| 209 on exact 1952 image | HOLD: host disconnected; last inspected case 1060, no complete PASS |
| 210 on exact 1952 image | NOT RUN to completion |
| Inherited decimal 203 | PASS observed; full temporary evidence needs recovery or hosted reproduction |
| Inherited original fill44 | Interrupted or completion unknown; no PASS claimed |
| Inherited scalar204, flip205, rawbool206 and original207 on 1952 | Full retained qualification still required |

The new `hia1952-extensions.yml` workflow reconstructs the original source ancestry, cold-builds the baseline and 1952 candidate twice, uses a complete private reference installation, executes all new and inherited gates on the same 1952 ELF, and archives complete evidence even on failure. A queued workflow is not counted as a passing qualification.

## Next implementation blocker

The next meaningful increment is typed rank-N graph/history integration. The source audit found F32 and inline-geometry assumptions in `to_strided_view`, `dtype_backward_admit`, `to_view_logical_offset`, `gradient_new`, `gradient_accumulate`, and `incoming_adopt_gradient`. These need real operation-44 history, retained parent/geometry ownership, typed gradient allocation/binding, correct first versus subsequent accumulation, and no-grad fill preserving history while incrementing the shared Version once.

Original differentiable fill cases 36–39 remain HOLD. They must pass their original complete predicates and a genuine view-to-backward-to-leaf-gradient path before their status changes. Widening a dtype whitelist alone would route non-F32 values into code still using F32 widths and arithmetic.

The full acceptance ledger remains unchanged: 2,590 native declarations, 688 derivative records and 17 subsystem contracts. Function count and finite numerical tests do not close those complete contracts.
