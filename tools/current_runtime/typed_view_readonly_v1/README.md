# Read-only opcode211 queries after parameter updates

The real typed-SGD differential exposed a side effect in the inherited opcode211 lookup: metadata/data reads called `u1542_rankn_adview_refresh`, which copied the current shared Version into an existing view's saved-Version field at descriptor offset656. After an in-place parameter update, an otherwise successful read changed Owner bytes.

This successor changes one callsite in `u1542_rankn_adview_command`. Actions2 and3 use a read-only lookup that retains the original public-handle, complete public-state and view-Version liveness checks. It returns the same node without writing the saved-Version field. Release action4 calls the original lookup. Create actions1 and5 retain their original callsites. The original refresh function is unchanged.

No SGD arithmetic, mutation, ownership or rollback predicate changes. The independent test retains both its complete-Owner read-only comparison and the original saved-Version assertion.

## Complete source evidence

The parent is the exact typed-SGD IEEE2201 source, SHA-256 `0218f6e081281abd2a3c8401e12d775fa2d84140395a68192ba128658af3a901`.

The complete previous211 command remains as a private alias. One new lookup helper is appended, and the other2200 inherited function bodies remain byte-identical. Both the single-callsite inverse and the complete aggregate inverse must pass. Checked-in HIA must exactly equal `emit.build()`.

| Artifact | Identity |
| --- | --- |
| Composed source | 6,862,022 bytes,2203 functions; SHA-256 `527eb76939c166d30f565ebe4144742f6f0559e1f0d1780783b4533ce1b9437a` |
| Authored helper | 1,466 bytes; SHA-256 `f328a3831bf4a681e035d109f3cbaeae1a2cd0fadbff66d79e10cf0848222faa` |
| Observed native ELF | 8,380,416 bytes; SHA-256 `35d5cf34d515a5c0bf8c6580bc44aeb51fb28c38a884b480e77ff3b5504857e5` |

The complete native cold build passed with40 units and41 native processes, no object reuse and all recorded inputs unchanged. The registered225/226/227/229 source-dispatch check also passed. These are build and source records; they do not establish a native runtime differential pass.

## Reproduce

After building the exact IEEE2201 parent, use a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/typed_view_readonly_v1/compose.py \
  --parent "$IEEE_BUILD/native/runtime.hepta" --output "$READONLY_BUILD/composed"

python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime "$READONLY_BUILD/composed/aggregate.hepta" \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name typed-sgd-readonly2203 --prefix hiatyped_sgd --output "$READONLY_BUILD/source"

python3 -I -S -B tools/current_runtime/linker_input32_v1/portable.py \
  --manifest "$READONLY_BUILD/source/manifest.json" --source-root "$READONLY_BUILD/source" \
  --compiler "$HIA_COMPILER" --linker "$HIA_LINKER" --output "$READONLY_BUILD/native"
```

Runtime evidence belongs to the separately maintained `tests/typed_sgd_v1` package and must identify this exact source/ELF. Empty-tensor backward support and owned optimizer state remain separate work.
