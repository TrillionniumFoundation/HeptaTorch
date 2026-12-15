# Typed owned momentum true-view lifetime gate

```sh
python3 -I -S -B tests/typed_owned_momentum_view_v1/run.py \
  --binary /absolute/new/native/heptatorch --repository /absolute/HeptaTorch \
  --output /absolute/new/lifetime12
```

The fixed population is Half/BFloat16 × rank 5/64 × count 0/1/33. Each case
creates two kind3 optimizers over one parameter and independent momentum
states. Opcode 159 identity permutation creates multiple true no-AD views,
including a view whose input is another view; all retain the original root.

The gate checks exact public/private/reference counts, root incarnation,
original saved Version, shared Storage/Version, visible updates, public-root
release before update, optimizer destruction before the last view, stale
handles and complete late-frame rollback. The unchanged physical reader checks
full geometry/table bindings. The unchanged original allocator inspector
proves the entire eight-table census and exact persistent descriptor-page
Storage/hold bijection after cleanup.

Each of 12 cases executes 45 frames, six exact pointer/length/byte rollback
refusals and twelve whole-Owner read-only frames. Complete native transport
and whole raw Owner snapshots are retained. Every snapshot is read back from
the lossless block store, checking its full digest and extent.

This native ownership gate uses exact quarter-valued arithmetic checks and
claims `actual_torch_executed=false`. It is separate from the unchanged
168-case actual-Torch owned-SGD test.

On source 7f39914d… / ELF 6b024142…, all 12 cases, 540 frames, 72 refusals,
144 read-only frames, and 1,212 complete Owner readbacks passed. Full report:
`88216525d923634bba104e4d6b26febeb5983ade7b333a46b212b5d941f411b3`.
The first draft's incorrect zero-allocator-rows assertion and exact producer
are retained separately; its replacement calls the original full allocator
inspector, which rejects every additional live object.

