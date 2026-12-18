# Current3379 F32 chains and retained nonleaf gradients

This component deterministically composes the complete received current3379 source into current3390. The accepted parent is exactly 11,077,742 bytes / `c9214eef78282883663fe8b186f5ca98e7905f7ce94ab52ae62365729e40ef2f`; the emitted candidate is exactly 11,114,946 bytes / `f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0`.

## Source changes

The component changes 21 existing functions and appends 11 complete HIA helpers. Eighteen replacements integrate retained gradients with the current suffix, prefix, double-matmul, partial-backward and shared-gradient routes. Three disjoint replacements admit F32 to the existing double-matmul predicates. All 3,358 other complete parent function bodies, all original signatures, and 17 complete dtype kernels remain byte-for-byte identical.

`derivation.json` carries every complete literal edit, original and derived function identity, exact occurrence count and byte position. Six helpers derive from complete existing allocation, accumulation, publication and clear functions. Five helpers are complete new definitions. The checked `helpers.hepta` and `replacements.hepta` files are the exact emitted HIA source fragments.

## Retained-gradient behavior

Public 93 enables retention for the admitted requires-grad matmul node. Public 94 reports its Tensor-row retention flag. Public 91 publishes its current gradient, and public 92 with gradient zero clears that binding. Existing leaf no-op behavior remains. This component does not add retained unary-node support or widen unsupported dtype and graph topologies.

Each nonleaf capture allocates an independent gradient. The first capture copies its upstream contribution; subsequent captures compute old gradient plus current contribution into a fresh gradient, with fresh Storage and Version objects. The prior gradient remains unchanged when a caller holds a public reference. The helper acquires the fresh private reference before unbinding the prior gradient. Original outer transaction cleanup reclaims unheld old gradients. There is no eager graph collection inside the new accumulation helper. Existing leaf gradient accumulation retains its original in-place behavior.

Current3379 has shared-gradient assignment and census wrappers absent from the historical3204 source. Their complete current bodies are the derivation inputs. Nonzero gradient assignment continues through every original shared-assignment block. The new zero-assignment bridge handles selected retained matmul bindings. The shared binding counter validates either an admitted leaf or an admitted retained matmul target.

Global gradient audit validates all descriptors and private bindings first, then performs the original high-rank/multiple-binding shared census while its temporary tally fields are still zero. Only after successful validation does it tally all validated bindings and compare the original private-reference counts. All tally writes follow successful validation. Original failure cleanup can still clear scratch fields after a rejected validation. Geometry, basic descriptor checks and the original cleanup rules remain enforced.

## Deterministic source admission

Run with the same isolated Python flags as the historical component:

```sh
python3 -I -S -B tools/current_runtime/rankn_f32_retain3379_v1/compose.py \
  --parent /absolute/path/to/current3379.hepta \
  --output /absolute/path/to/new-output-directory
```

The command requires the exact twelve-file component inventory, validates every complete input pin and rejects duplicate JSON keys, nonfinite JSON constants, symlinks, multiply linked files and files changing during a read. The output directory must be new. It writes the complete aggregate and a source-admission report, then reads the aggregate back.

The emitter applies all complete replacements in retained-first order and independently in F32-first order, appends the exact helper suffix, and requires identical whole candidates. Both application orders have full global and coordinate inverses restoring the entire fixed parent. It verifies every unchanged parent body, every complete helper derivation and the exact candidate SHA.

The composer runs the unchanged original parser, block checker, SSA-slot checker and call/DAG checker. Original per-unit compiler and linker budgets remain unchanged; the highest permitted SSA slot is 2047. This source command does not execute the native partitioner, compiler, linker, resulting ELF, Torch reference, or public numerical scenarios. The original separate rng03 module still provides the original round_f16 and round_bf16 exports; support bodies are not appended to the aggregate.

## Evidence and qualification

The complete source construction, full literal parts, strong typed-SSA checks for all 32 changed/added functions and the full call graph are frozen in source capsule `154ff572ac696c091b067ecb690506fc59f7cedf`. Its scope is hosted source verification. The accepted parent comes from complete parent receipt `c9cc56e274095fbf760212e9b330ba62269b02cf`. The manifest binds the complete source inputs and lineage.

Current public graph execution is recorded separately with exact runner/source identities and complete original entry requests, replies and Owner-state deltas. Existing historical3204/3215 public results and native qualifications are not inherited. New Python, native and Torch qualification remains pending. This component is isolated and keeps production qualification at HOLD; it does not change a default runtime or claim the full PyTorch rewrite is complete.

The incomplete historical future-profile sketches are not accepted inputs. Only the received full current3379 parent above can emit this component's current3390 candidate.
