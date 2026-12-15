# Typed Saved219: complete HIA source and independent reconstruction

This is the first source publication of the bounded CPU no-gradient Saved snapshot successor. The source is [tools/current_runtime/typed_saved219_v1](../../tools/current_runtime/typed_saved219_v1/VALIDATION.md). Its wire opcode is 219 with create/check/unpack/release actions.

The candidate contains 2,090 HIA functions. Relative to the complete 2,077-function parent, 2,075 old bodies are byte-identical; thirteen functions are added and only the command dispatcher and the exact private Saved-hold audit call change. The private metadata allocation is 160 + 16 × rank bytes, with a separate tagged format. A Saved value owns copied geometry and retains Storage and Version independently of its original Tensor descriptor. Version comparison occurs when checking/unpacking; a stale snapshot can still be released.

The admitted source domain is six public dtype codes, rank 0–64 and bounded valid nonnegative geometry, including empty/overlapping layouts, for detached no-gradient snapshots. This does not implement the complete upstream SavedVariable autograd metadata, hooks, inference or forward-AD contract.

## Complete evidence

- [source-master.json](source-master.json) and [complete-source-review.json](complete-source-review.json) bind all ten source files and both complete aggregate bodies. The upstream SavedVariable files retain their original pinned source.
- [peer-source-review.json](peer-source-review.json) preserves the independent static whole-body review, its complete checker and original failures. No product execution is attributed to that review.
- [root-source-reproduction.json](root-source-reproduction.json) and [root-source-process.json](root-source-process.json) record ROOT's actual original Node composer execution, exit 0. The 6,586,178-byte aggregate, 230,440-byte inverse and 2,346-byte report are each byte-identical to the original outputs.
- [root-source-binding.json](root-source-binding.json) binds the entire parent aggregate to the current publication parent and checks all 27 source/native/pure files in full.
- [root-execution-sdk.json](root-execution-sdk.json) retains the original ROOT execution results for source reproduction, cold reader and native record reader.
- [Own cold build](../typed-saved219-cold-local-v1/README.md) and [original 36 native cases](../typed-saved219-native36-local-v1/README.md) have separate actual records.

The generator's original source-report.json truthfully remains a historical source-only receipt. Later execution results are separate evidence; its null execution slots were not rewritten.

## Source reproduction

From the repository root, choose an absent output directory:

```sh
node tools/current_runtime/typed_saved219_v1/compose.js tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta /tmp/heptatorch-saved219-new-source
```

This runs the source composer and typed SSA checks only. It does not execute the formal Python parser, compiler, linked native runtime or Torch.

The default profile remains 800 functions / 15 units. Full PyTorch contract closure remains 0/2590 native declarations, 0/688 derivative declarations and 0/17 system contracts.
