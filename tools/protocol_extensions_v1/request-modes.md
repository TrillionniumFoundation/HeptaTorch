# Registered optimizer request modes

`request-modes.json` registers opcode 72, optimizer kind 3, request word 2 equal to 1. It allocates no opcode. The existing `registry.json` continues to cover the separate extension-opcode allocation 225–229; neither registry claims coverage of unlisted wire contracts.

The registered mode returns a versioned 64-byte result. Transport status zero with header value zero reports a captured optimizer RuntimeError; header value one reports a completed step. Both keep the state already committed by that operation. A transport failure rolls back the complete frame. The decoder in `tools/current_runtime/typed_owned_sgd_captured_v1/client.py` exposes these as distinct outcomes and can raise the exact locked-reference RuntimeError.

Only a live kind-3 optimizer selects the new path. A stale handle with mode 1 follows the unchanged old handler's mode rejection (status 7); the old mode-zero stale-handle control remains status 1. Both are transport failures with complete rollback.

The source checker requires the exact six registered complete HIA functions, the unchanged kind dispatcher, complete old command and positive-node publisher aliases, and exact protocol/client files. It reads the opcode and mode comparisons together and verifies the emitted opcode. The 2,299 successor includes the corrected empty-state publication path.

```sh
python -I -S -B tools/protocol_extensions_v1/check_modes.py \
  --runtime /absolute/path/to/aggregate.hepta --require \
  --output /absolute/path/to/fresh/mode-source-check.json
```

Without `--runtime`, this checks the declared source files. Without `--require`, an earlier runtime may report that the mode is absent. A runtime containing the mode must match all registered bodies. These are source-consistency checks; executable behavior is covered by the independent [actual-Torch captured-error regression](../../tests/typed_owned_sgd_captured_v1/).
