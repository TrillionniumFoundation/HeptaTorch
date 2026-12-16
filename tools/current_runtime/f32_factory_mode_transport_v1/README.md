# Per-call explicit F32 factory modes

This stage adds a distinct backward-only wire record to the complete explicit-mode 2452 candidate. It takes the original 2440 source, executes the frozen argument-propagation constructor, and then derives the 2454 candidate. The whole original 2440 inverse and the complete intermediate source admission are retained.

The source remains unqualified. Original 720 failure is preserved and public qualification remains **HOLD**.

## Construction

```sh
python3.12 -I -S -B tools/current_runtime/f32_factory_mode_transport_v1/compose.py \
  --parent reports/f32_factory_explicit_modes_v1/original2440.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --output /absolute/path/to/fresh-output
```

Outputs are `aggregate.hepta` and `source-admission.json`. The full candidate is 7,659,142 bytes/SHA-256 `34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314`, 2454 functions. No compiler, result executable, or Torch is started by this constructor.

The source-admission schema is `heptatorch.f32-factory-mode-transport.source-admission.v1`; its status is `PASS_COMPLETE_F32_EXPLICIT_FACTORY_MODE_WIRE_SOURCE_AND_INVERSES`. `original_source` identifies original 2440, `parent_source` identifies intermediate 2452, and `source` identifies final 2454. `complete_factory_mode_source_admission` is the entire output of the frozen original argument-propagation constructor. `complete_whole_source_inverse` checks all four edits back to every byte of original 2440.

## Record

Each command is the existing 64-byte, eight-u64 record:

| Word | Meaning | Required value |
|---:|---|---|
|0|Opcode|60012|
|1|Protocol version|1|
|2|Backward action|1|
|3|Public F32 rank 2 to 4 result handle|Existing real handle|
|4|Optional seed handle|Existing original backward contract|
|5|Retain graph|0 or 1|
|6|Deterministic algorithms|0 or 1|
|7|Fill uninitialized memory|0 or 1|

The handler validates all framing and boolean words before dispatch, uses the original F32 selection, public-node/descriptor checks, response-space checks, initial-node capture, `finish_command`, and response emitter. It calls `backward_command_factory_modes` with both booleans. The response has actual opcode 60012; callers must retain this value and must not relabel it as 57/217/221.

The old `command` implementation is retained completely under `f32_factory_modes_previous_command`. Only the top-level command wrapper changes; every other 2452-parent function is byte-identical. The original 221/v2 and 221/v3 handlers, frame admission, Owner transaction/rollback, post-command synchronization, allocation routines, getters and publication functions remain unchanged. No Owner/header field, mode cache, or global mode state is added.

The exact parent has no 60012 constant declaration. Source-level constant propagation through 70 complete ordinary dispatch functions reaches the original unknown-opcode error 4. This is a static namespace reservation proof over the sealed parent, not a native probe. The full route and complete function identities are retained in the source ledger.

## Source checks and qualification scope

All three new or replaced functions pass complete source SSA argument/type/return/reachability checks. Their maximum arity is 9, within the unchanged 16-parameter native gate. The previously added factory-mode functions retain their original max 16 bound. All four source edits pass full forward, positional inverse and global literal inverse.

A separate per-run Python adapter may translate the three original backward command forms to this new record. That adapter must preserve all other original physical commands, bytes and original lifecycle predicates and keep the actual response opcode. Reports must distinguish the original recipe's requested entry from the actual 60012 entry. The separate default 01 run still tests the actual original legacy interfaces.

Fresh reference observations must set both real Torch flags explicitly, read them back, run each complete original graph, and restore the prior pair and warn-only setting in finally. Four-mode numerical comparison and all full native/Owner predicates remain future execution gates. This source package transfers no historical numerical PASS.
