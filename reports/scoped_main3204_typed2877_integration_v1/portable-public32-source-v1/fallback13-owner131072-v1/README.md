# Thirteen fresh public32 fallback pairs

This corpus executes the complete original 2877-function aggregate and the corrected 2908-function public32 aggregate from the unchanged original Owner initialization: 64 slots and a 131072-byte pool. Every case rebuilds its public setup in both definitions. The new pair selector returns zero and preserves the whole setup buffer, then the old and current public opcode 32 trajectories are compared byte for byte.

The result covers 13 finite pairs: 2 old successes and 11 old refusals. The independent readback reconstructs 316 complete state boundaries, 106 client request/response frames and 132 source entry attempts. It compares all original/current cloned, trial and committed state bytes and all reply bytes. Eight independent numerical reference values are verified in both versions for the two success cases. Each case and its readback receipt was persisted and read in full from GitHub.

## Cases

| Case | Original and current status |
| --- | --- |
| Low-rank F32 | 0 |
| Low-rank F64 | 7 |
| Low-rank F32 through the original AD path | 0 |
| High-rank direct leaf requiring grad | 7 |
| High-rank dtype mismatch | 7 |
| Actually released left handle | 1 |
| Left handle with a wrong generation | 1 |
| Left handle of Storage kind | 1 |
| Zero left handle | 1 |
| Unknown malformed kind-254 alias | 1 |
| Released right handle after a valid high-rank left operand | 7 |
| F16 TT triangle | 7 |
| BF16 TDL gradient | 7 |

The TT and TDL cases each execute all six original creation, gradient and publication frames in both source definitions. All 24 setup-frame executions are fresh. Their complete resulting states match the independently pinned published historical bytes, followed by fresh opcode 32 calls. The historical files and exact identities are listed in manifest.json.

## Reproduction and evidence

run-source-fallback.js contains the complete runner. runner-provenance.json retains its complete source and lossless initial-state encoder, including the explicit boundary for an earlier unpublished setup-harness failure. evidence-readback.js contains the exact independent reader used on all thirteen persisted reports. reader-provenance.json binds the full original reader and the full new comparator through one explicit whole-function replacement with both whole-source inverses. This source derivation does not claim the two different readers have identical semantics.

Each cases/*.json file has complete original and current public request/response histories, complete actual entry-attempt deltas, the read-only selector observation and the full final state. The source engine, original transaction session and independent numerical reference are pinned by the manifest and preceding packages. Each readback/*.json file is the result of reconstructing the entire corresponding remote capsule. The complete source-map identity uses compact JSON of full [name, body] entries sorted by JavaScript localeCompare, as specified exactly in the manifest.

For native replay, begin with the unchanged original Owner and its empty initialization frame from the public13-owner131072-v1 package. Replay the current complete_public_histories sequence as client requests; recorded internal capacity attempts are not extra requests. Actual native execution of this target remains a separate qualification step.

These finite source-model comparisons do not establish exhaustive fallback equivalence, native or Torch results, current3204 integration, or full PyTorch coverage. Valid aliases are not categorically rejected. A public no-grad operand bound as another owner's .grad is a separate admitted case; its F32 witness is published separately.
