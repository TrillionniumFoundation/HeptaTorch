# Ordinary F32 PReLU, Tanhshrink and capacity source snapshot

This self-contained snapshot rebuilds the HIA native image `4b2f88beb8316e5773921e5464b701aa6d69cce2b0c963abbdd2e0e6ea34eb8b`, 16,764,928 bytes. It contains all 82 source files and 14 Python client files, the pinned compiler and linker, four complete parent source/client trees, explicit whole-function changes, fixed comparison controls, and the stored qualification records.

## Qualification status

The original 3,354 cases passed on this exact image. The newly frozen Frac population observed 168 cases: 89 passed and 79 remain open. The total is **3,522 observed, 3,443 passed and 79 failed**. The image is a partial qualification; it does not complete a PyTorch rewrite.

| Fixed population | Cases | Passed |
| --- | ---: | ---: |
| Mish inplace | 152 | 152 |
| Saved messages | 42 | 42 |
| Hardtanh and ReLU6 | 252 | 252 |
| LeakyReLU and Threshold | 324 | 324 |
| F32 normalization | 494 | 494 |
| Hardsigmoid composition and mutation | 192 | 192 |
| Hardswish composition and mutation | 192 | 192 |
| Softplus | 200 | 200 |
| Softsign | 200 | 200 |
| ELU, CELU and SELU | 410 | 410 |
| Hardshrink and Softshrink | 392 | 392 |
| Tanhshrink | 200 | 200 |
| PReLU and independent Saved checks | 304 | 304 |
| New Frac population | 168 | 89 |
| Total | 3,522 | 3,443 |

The 79 Frac failures are gradient version differences: the fixed Torch reference reports version 1 and both the fa36 baseline and this capacity candidate report version 0. All 168 baseline/candidate semantic observations and native/replay wire records matched. The observed forward/backward F32 values, including special values, matched the fixed Torch reference. These facts establish preservation by this capacity change while leaving the existing gradient ownership/copy/accumulation issue open. No version field was patched to hide the failures.

The original controls, complete case populations, numerical policy, CPU dispatch and Owner/fresh replay checks remain frozen. There are 28 configuration-only normalization cases. The bounded messages group retains its original 168 Owner audit events and 42 fresh replays. No parent image score is transferred to this image.

## Restore and verify

Use a fresh output directory for each command, with Python assertions enabled. These commands use only the Python standard library and the included tools.

```sh
python3 -I -B -S restore_source.py --output restored
python3 -I -B -S verify_source.py --package restored --inverse-output reconstructed-parents
python3 -I -B -S verify_qualifications.py --package restored --output recomputed-qualifications
python3 -I -B -S REBUILD_SOURCE.py --package restored --output cold-build
```

The restore script validates exact namespace membership, shard hashes, every decoded member, its byte count and mode. The source verifier reconstructs all four complete 82/14 parent trees, checks all old function ABIs and owners, verifies query edit commutativity, the real typed-import changes, unchanged module dependency edges and all 14 original limits. The explicit Frac proof preserves the complete scalar subtraction donor operations, formal/actual SSA mapping and return value, and reverses the whole caller exactly.

The qualification verifier re-executes the original comparison programs over stored observations. It expects and preserves the Frac comparator's failure status and all 79 original failure rows. Its successful verification result means that the declared partial results were reproduced; it does not mean that all behavioral cases passed. It also recomputes the stored fa36 Frac baseline with the same frozen reference. No native runtime or Torch behavior is executed by this verifier.

The rebuild script cold-compiles all 64 object files and links one new image, verifies all 65 products against their original hashes, checks all 24,060 relocations, and reconstructs the full link request. It does not execute native behavior. The image has 12,288 bytes of headroom under the unchanged 16,777,216-byte limit.

## Source and evidence structure

`SOURCE_BUNDLE.json` and `source-shards/` encode the complete source payload. `changes/functions/` presents the seven changed complete functions relative to fa36, with exact before/after bodies. Three client files changed and eleven remain byte-identical. All 4,352 existing function owners and ABIs are preserved. The four parents are 3cfc, fa36, the frozen capacity-v3 donor and PReLU-v5.

The restored payload includes fixed plans, workers, comparers, reference/current observations, original admission and cold-build records, the four-parent inverse, all current authority streams, and preserved failed attempts. Larger historical raw trace archives use the separate `ordinary_f32_api_prelu_tanhshrink_capacity_evidence_r46_v1` namespace.

Public identity projection replaces private paths and network identities, including values inside nested JSON strings and declared encoded logs. Full source and client bytes remain exact. For six path-bearing public plans, only the declared plan identity in the corresponding observation headers is rebound; the additional Frac baseline is handled identically. Complete forward/reverse field proofs preserve every case, semantic value, Owner/replay result and comparator byte. The private originals and projection ledger remain in the complete internal handoff. Recursive scanning runs on decoded payloads as well as visible files.

The source snapshot, its four parents and its original controls are frozen. Future capacity or Frac repairs require their own actual qualification on the resulting image.
