# Saved-axis-preserving half-view source composition

This sibling entry fixes the exact preimage conflict found when the original combined source composer was executed on restored CDE822e and half18. The original `COMPOSE_RESTORED_SOURCE.py` remains byte-identical because later source packages use its fixed helper functions.

## Exact change

CDE822e already carries the original axis buffer and two raw arguments through `rankn_views_tensor`. The frozen half-view edit expected the earlier four-argument edge. This entry matches the complete 22,575-byte CDE function, then adds `half_edge` with those same three saved arguments. Its successful branch forwards all seven arguments to the existing `edge_record`; its rejection branch keeps the original `retain` call. All 30 other current blocks, including all nine saved-parameter allocation, storage and hold blocks, remain byte-identical.

The complete corrected function is 23,111 bytes, SHA256 `fd8856c2c01e67e156a944b669ae66088d82084ee0ca8acb086bf15f3d7b55ae`. It adds one block and three instructions relative to its CDE predecessor. The public function ABI is unchanged.

`RANKN_VIEWS_PROJECTION.json` contains the complete common, frozen-half, current-CDE and corrected bodies. It records both complete forward orders and their inverse spans. The source entry checks exact before/after identities for all eleven view targets; it retains the existing 7,450-byte F64/half low-scatter union and 16,915-byte retired/live local union. The original eighteen-function half composition, two repair orders, shared predicate projection, 64 source units and fourteen resource limits are unchanged.

## Invocation

```sh
python3 -I -S -B tools/current_runtime/combined_cast_half_view_projection_r47_v2/COMPOSE_RESTORED_SOURCE_V2.py \
  --repository CHECKOUT \
  --cde-assembly RESTORED_CDE822E/candidate \
  --half18-assembly HALF18/assembly \
  --output FRESH
```

The original resource declaration is 180 seconds and 2,147,483,648 bytes. The output layout and report status match the earlier source entry: `candidate/{source82,client14,canonical-client14}`, `STATIC_SOURCE_INDEX.json`, and complete compressed two-parent inverses. Optional `--unified-clients` accepts the published unified client root exactly as before. No client code is changed by this entry.

## Evidence boundary

The first entry's actual source failure is retained. This package was constructed and checked in JavaScript; Python, the original HIA source gate, a cold build and native execution had not run when these files were frozen. Actual execution results must be recorded separately. The new entry runs the unchanged original source gate and fails on any source, ABI, dependency or resource violation. It does not inherit a native qualification and does not relax unique-preimage checks.
