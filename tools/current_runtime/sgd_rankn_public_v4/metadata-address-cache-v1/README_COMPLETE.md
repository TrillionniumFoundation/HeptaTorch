# Guarded metadata addresses: completed source and public-model repair

This isolated candidate replaces one existing permutation function and adds one guarded address helper. Its complete runtime is 15,737,580 bytes, SHA256 `9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d`. The package contains 113 files, 64 units, 4,525 functions, 44,599 blocks and 210,366 instructions. All 4,524 original function ABIs and the other 4,523 complete runtime bodies remain unchanged.

## Actual outcome

The original af72 public cases 22 and 23 completed their semantic assertions but failed the original 90 CPU-second admission at 102.80854000000001 and 101.662214 seconds. Both complete failures are preserved.

On this new source, those same complete cohorts passed all 16 original frames at 79.089525 and 84.07523 total child CPU seconds, with wall times of 80.65362806199846 and 85.89336295300018 seconds. Both processes exited zero, were reaped, produced both EOFs, and were not retried. The original 90 CPU / 120 child wall / 150 outer wall / 2 GiB / nice 19 limits and 20 million VM-step limits remain unchanged.

An independent reader consumed 688 complete old/new evidence files, including 423,389,372 decompressed bytes. All 32 frame observables, all complete snapshots, and 272 nontrace request, response, Owner and scratch payloads were byte-identical. Total public steps fell from 13,983,761 to 11,872,582 for case 22 and from 14,002,486 to 11,891,307 for case 23. This reader did not execute the VM, Torch or native code.

The complete parent and candidate source gates passed under the original source budget: 7.292441 total child CPU seconds and 7.774064125998848 outer elapsed seconds, with the original 10 CPU / 15 child wall / 20 outer / 256 MiB / nice 19 limits. All 14 source limits are preserved.

## Source change and safety boundary

The changed function is `r56_sgd_rankn_shared_cached_permutation_v4`; the new helper is `r56_sgd_rankn_guarded_metadata_address_v5`. The candidate normalizes six metadata/permutation addresses only after the original snapshot prefix and only when all range, tag, rank and capacity-word checks succeed. Metadata values are still read on every original comparison. The original comparator, stable tie handling, singleton and zero-stride behavior, branches, and sorting stores are retained. Rejection falls back to all original addresses.

The helper's fixed assumptions are 64-bit usize, the actual complete memory buffer, and the source-owned capacity word at [139280,139288). The guarded permutation write window must be disjoint from that word. Metadata may alias the permutation buffer; the code does not cache those values. Concurrent external mutation is outside this source-model contract.

The original HIA VM exercised 3,600 guard boundary cases, 16 complete buffer/alias/first-trap comparisons, and six effective HIA mutants under the original source budget. The full proof and complete comparison/write closure are preserved. No Python numeric replacement or VM host cut was introduced.

## Complete custody and retained failures

`complete-capture-v1/INDEX.json` describes all 107 complete Git-frozen transport parts. Reassembling their base64 payloads in index order gives the entire 20,954,474-byte ZIP with SHA256 `c73c81b0ffe1de3d53b39946d690ef0344dbceb06f65d2cfccbe4a6a05e76124`. Every part, archive member, gzip body and complete inner package was read and hashed.

The outer archive has 795 members and 91,815,835 decoded member bytes. It contains all old/new public traces, buffers and terminal streams, source controls and complete inverses, the guard proof, both source versions, the original 6e6 and af72 runtime inputs, and the successful 113-file package ZIP. The only omitted physical duplicates are the expanded 113 files, all individually compared byte-for-byte with that complete inner ZIP. Their physical identities and full pins are in the census.

The first source package's final-LF parser rejection is preserved. Version 2 removes only the redundant final LF from the runtime and unit envelopes; all HIA function bodies remain identical. The first independent reader's wrong old-terminal path and its exact one-edit correction are also preserved. Neither failure is rewritten as success.

## Qualification

These are complete finite public source-model observations and source-gate results. This source has not yet been natively compiled, linked, independently machine-read or executed through the native application entry. No af72 native qualification, whole SOURCE admission, Core grant, new declaration qualification, or result from other public cases is inherited. The separate compression composition must retain exact function relations and obtain its own original gates.
