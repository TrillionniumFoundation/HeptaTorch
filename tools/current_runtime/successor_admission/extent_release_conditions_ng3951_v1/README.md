# Conditional extent release: corrected scan domain and complete evidence

This package preserves a corrected local source proof for `so_extent_release`, its complete v1 history, the independent review that found the scan-domain defect, and fresh reproductions of the corrected v2 model. The native HIA function remains byte-identical: 9,986 bytes, SHA-256 `613cdb472be97b32c56080117fbf7c1bff244e966919795a4ed281d66ffffd3b`.

The local result is conditional on an admitted owner layout, a sorted and disjoint free list, a legitimate released interval, and the stated primitive/removal contracts. Global memory induction, caller ownership composition, source33 admission, original35 qualification, default promotion, and completion of the rewrite remain false. The package executes source proofs and their controls; it does not execute a native runtime or a Torch oracle.

## Reproduce the complete package

Choose a fresh output directory outside this package:

```sh
python3 -I -S -B tools/current_runtime/successor_admission/extent_release_conditions_ng3951_v1/recover.py --output /tmp/heptatorch-release-independent
```

The command verifies every compressed transport part, the complete compressed and raw tar hashes, CRC64, every CAS member, every logical original, and every file mode. It records new physical identities for restored files. It checks all four preserved actual runs, all source bindings and control originals, the old complete-domain claim's withdrawal, the original independent diagnosis, and every member of the retained 192-file v1 review archive. It then runs the frozen corrected `run_proof.py` in a fresh output directory with its original 300-second limit.

The final status must be `PASS_COMPLETE_RELEASE_RESTORATION_AND_FRESH_CORRECTED_MODEL_REPLAY`. Three complete proof objects must equal the corrected original actuals byte-for-byte. The two exhausted scan traces must also equal the original independent diagnosis. A restored inode or timestamp is never substituted for the original execution identity.

The published command was actually run from the complete recovered core capsule: 562 originals and 102,310,884 bytes were restored, all preserved evidence checks passed, and the corrected proof was rerun successfully. The recovery took 12.390 seconds internally and its complete outer execution took 12.502 seconds, with exit 0, both streams at EOF, and no stderr. All newly generated evidence from that recovery is itself preserved in the second archive.

## Defect found and corrected

The old model admitted `S <= 65536` and `F <= S+1` but restricted the generic scan counter to `J <= 65536`. At maximum capacity a legal scan can finish with `J = F = 65537`. Thus the old input model omitted an exhausted cutpoint even though its finite checker execution passed. Its complete-domain coverage conclusion is explicitly withdrawn in `previous-model-status.json`; its successful execution records are retained as historical facts.

The independent witness uses:

| Value | Witness |
| --- | --- |
| Slot capacity `S` | 65536 |
| Free count `F` | 65537 |
| Pool size `P` | `64*S+16 = 4194320` |
| Free rows | `(64*i,16)` for every `0 <= i <= S` |
| Allocated gaps | `[64*i+16,64*(i+1))` for every `0 <= i < S` |
| Released interval | `[32,48)` inside the first allocated gap |

All 65,537 free rows were checked for alignment, bounds, order, disjointness, and separation from the release. Executing the complete original source segment at `b5` with `J=F=65537` moves to `b10` with counter zero. Executing the exhausted `b10` segment returns status nine because the table is full. Neither segment accesses an out-of-list row. This diagnosis concerns proof-domain coverage; it is not an observed native runtime failure.

The corrected model explicitly admits `0 <= J <= 65537` and requires the generic counter range to cover the complete free-count range. The accessed-row bound remains `J <= S`, derived from `J<F` and `F<=S+1`; insertion separately requires `J<=F<=S`. Enlarging the scan domain does not grant permission to access row `S+1`.

The new controls preserve both complete exhausted source traces and actively narrow the model back to 65536, requiring rejection with `scan-index domain includes the maximum exhausted counter`. The 15 original semantic source mutations, 12 interval cases, and 25 perturbed affine equalities remain intact.

## Actual v2 evidence

The corrected source is independently checked over all 33 blocks and 210 instructions, with five complete source segments and four loop cutpoints. The original 4,096-step and 128-guard transition budgets are unchanged. Exact affine identities supply the numerical bounds; the complete proof document and independent review give the list-induction argument under the explicit premises.

| Complete proof object | Bytes | SHA-256 |
| --- | ---: | --- |
| Typed source transitions | 240,687 | `fa80863a1dcd64bbfdf47b66814ad581ac301d6c6c9758c2d8d56e733bd6ae37` |
| Integer bounds | 16,814 | `9ea9dace372272995a61a47ef9da5242864bfbbaa0e99e04ddd12118d79f566e` |
| Semantic, interval, affine and boundary controls | 19,033 | `3b8e29cc174d486c1ac2c5fb161d7e57a41dfe8a0cce8d8b08c1aca3fa9346df` |

The root v2 run completed in 2.524 seconds. The independent fresh copy completed its original checker in 2.053 seconds. Both retained every original input's complete bytes and physical identity through execution, and both produced the same three proof objects. The subsequent public recovery ran the same proof again from newly restored originals.

The native source closure includes the entire current projected source, 11,882,484 bytes with SHA-256 `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`, and the entire predecessor, 11,423,800 bytes with SHA-256 `8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2`. The complete release, remove, getter, and setter bodies must be byte-identical between these sources and their captured individual files.

## Conditional transition and frame argument

For the admitted layout, `4 <= S <= 65536`, `16 <= P <= 2^30`, and `0 <= F <= S+1`. Free extents have positive aligned lengths, lie within the pool, and are sorted and pairwise disjoint. A positive released interval must belong to the releasing operation or to a newly added pool tail. Range and overlap checks alone do not establish ownership.

| Loop | Invariant and progress |
| --- | --- |
| Overlap scan `b5` | The owner is unchanged and the release is disjoint from every preceding free row. Each successful step advances the counter and decreases `F-J`. A true overlap returns nine before writing. |
| Adjacency scan `b10` | The full overlap result holds and no earlier row matched either adjacency. Left, right, or two-sided coalescing adds exactly the released interval. An unmatched step decreases `F-J`; a full table fails before writing. |
| Backward insertion `b24` | The original prefix and already shifted suffix are preserved. The rank `2*J+continue` decreases by two on a shift and one on a stop. Filling the final hole yields `F+1<=S+1`. |
| Forward coalescing `b30` | The sorted disjoint list keeps the same union; all earlier pairs are coalesced. Merging the next row or advancing the index both decrease `F-J`. |

Zero length returns zero without a read or write. For positive length, the false error guard establishes `q<=P`, then `n<=P-q`; therefore `q+n<=P` without unsigned wrap. Alignment and nonzero length imply `n>=16`. The 25 integer results are checked as exact nonnegative combinations of declared inequalities, with signed coefficients used only for declared equalities. A 64-bit coefficient check establishes the base-16 decomposition. These are conditional integer identities, not sampled-capacity arguments.

Let `H=139264`, `B=128+512*S`, and `D=144+552*S`. Direct writes occupy the count word `[H+32,H+40)` or a valid free row `[H+B+16*i,H+B+16*i+16)` with `0<=i<=S`. Such a row ends at least 96 bytes before `H+D`, starts at least 2,152 bytes after the capacity word ends, and has physical end at most 34,742,416. The valid-index remove contract confines its writes to the appropriate suffix and count word. The resulting local frame preserves `S`, `P`, all slot rows, and the data pool under those contracts and layout premises.

The memory checker preserves possible interference for unknown, malformed, or potentially wrapping intervals and for different symbolic owner names. Its additional rule excludes an interference only when two complete nonwrapping interval enclosures are disjoint. Rejecting an endpoint exactly at `2^64` is conservative. The original modular-difference rule is retained unchanged. An exact whole-file inverse verifies that the shared derivation module's only extension is this interval predicate, its read filter, and its recorded evidence; the unsigned arithmetic module is byte-identical to its retained upstream source.

The eight-byte `so_uget`/`so_uput` contract and the valid-index ordered deletion contract for `so_extent_remove` are modular dependencies. Complete helper-body identity is preserved, but merely naming or hashing a helper does not prove its contract. Their separately established source results must be joined with the matching bodies before a global invariant is admitted.

## Caller boundaries

All three complete projected direct caller bodies and their actual call lines are retained. The package does not infer a compiled private-function caller census from the projected source.

| Caller | Checked source ordering | Remaining composition |
| --- | --- | --- |
| `so_state_migrate` | Initializes and copies the destination, releases the newly added tail when the pool grows, and returns the release status. | An admitted destination, `S_new>=S_old`, `P_new>=P_old`, source/destination separation, correct copies, and an unpublished destination during the transition. |
| `so_storage_release` | Live strong count above one only decrements. The release branch has strong count one. A nonzero release status returns before cleanup; success drops or retires the slot. | Legitimate exclusive storage ownership, stable slot lookup and removal contracts, and a pending-release phase completed before publication. |
| `dview_trim_preserve` | Checks uniqueness, zero offsets and aligned capacities. It releases the aligned tail, then writes the new logical length and capacity only after success. | Exact lookup/alignment contracts, bounded storage extents, an owned tail, slot stability, and correct error/status framing. |

During an internal release, the released portion is owned by the operation and excluded from other live reservations. The caller must complete its row update before exposing the owner or allocating again. The package retains this pending-state obligation explicitly; the raw source ordering is not promoted to a completed ownership-composition proof.

## Complete originals and custody

| Group | Logical files |
| --- | ---: |
| Complete root v1 directory | 129 |
| Complete root v2 directory | 85 |
| Independent v1 snapshot, actual run, diagnosis and reviews | 193 |
| Independent v2 snapshot, actual run and review | 147 |
| Original 192-file independent v1 capsule and metadata | 5 |
| Executed sealing sources and full publication-copy ledger | 3 |
| **Core archive** | **562** |

The core archive is 5,651,528 compressed bytes with SHA-256 `65109ad61548a18801449431ed3eccf4d88859ae8b85adffab80625d210111c4`. Its 101 unique CAS payloads represent 102,310,884 logical bytes. Its manifest preserves every original path, mode, content identity, and observed physical identity. The publication-copy ledger separately records the actual source identity and the identity of each staged copy.

The original v1 review archive remains byte-identical at 2,786,544 bytes, SHA-256 `8825ef454c93315d3196c2decc94c1752cfc2555fe23f92af4748d77c3cf7355`. The verifier reads all of its members, all 192 logical originals, and its complete raw tar, and checks each file against the corresponding independently preserved v1 evidence.

The portable-review archive adds 84 files and 1,671,520 logical bytes, compressed to 87,364 bytes with SHA-256 `b3d13dc4128f380b9a12044d136a4cb2cd79a25dd25c35fa209a3cc6e9ff147a`. It preserves every new recovery and execution record, its sealing source, and the full coverage ledger. The 562 restored input copies and one compressed transport copy are already present exactly in the core archive; every such materialization and its new identity is accounted for. No newly generated execution record is omitted as reproducible.

The archive codec is preserved from the complete owner-proof publication, with its full retained decoder and exact derivation included. This shared archive format carries no transfer of proof qualification. `package.json` pins the core transport index and all six core tools; the final publication manifest covers every shipped file. Full original controller requests, stdout, stderr, terminal records, source snapshots, invalidated conclusions, diagnoses, reviews, and proof outputs remain available in the restored tree.
