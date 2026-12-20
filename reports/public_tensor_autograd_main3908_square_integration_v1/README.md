# Square complete source integration

The 28 production files integrate the unchanged Square component into the main3908 public Tensor/autograd frontend. The production parent is Div 1352eeebb347f6c07702da5f58e6b6779ceb57b9; the unchanged component and independent component peer were published at a5277c425740af1b66712a4816ec4bc76693f4e3.

## Behavior and preserved boundaries

The existing 64 autograd cases and eight baseline cases per image remain. The full fixture now has 72 cases, 945 actions, 512 captures (510 case captures and two original lifetime captures), 176 grad actions, 35 host refusals, and eight original native refusals. The API has 79 direct class methods: Tensor 35, Runtime 43, NativeError 1. The nested decoder pairs function is separate.

Square uses existing public3/op16, kind51, forward mulf(x,x), and backward mulf(upstream,mulf(0x40000000,x)) in that exact order. No Python numerical or gradient fallback is added. Owner/session behavior, retained-gradient and matmul eligibility, native limits, and all original numerical comparisons remain. Three new host boundaries reject a closed tensor, an extra positional argument, and an out keyword without emitting native frames.

All four occurrences of the three original warning helpers, the complete 14,030-byte warning control, the 326-site getw condition, and all 11 getw controls remain. Both source-check entrypoints apply the verified Square beforeimage before the original Div/Sub/Abs/Neg gates. The main workflow keeps all 52 steps (46 inline and six split YAML items); the warning workflow keeps three. Only pin dictionaries change.

## Exact reproduction

Five generators reproduce all 28 sources and all 105 edits over 26 existing files. Every edit has complete before/after text and forward/reverse/second-forward verification. All 21 historical lineage rows remain: 12 append exact edits and nine remain unchanged.

Read replay-input.json and the exact identity, UTF8, and Git sources it names. Instantiate identity with new Function(identityRaw)(), UTF8 with new Function('return ('+utf8Raw+');')()(), Git with new Function('return ('+gitRaw+');')()(UTF8), and replay with new Function('return ('+replayRaw+');')()(identity,UTF8,Git). Invoke replay(packet, readRaw, capture). readRaw receives (blob_sha,label,complete_pin) and returns the complete immutable UTF8 source. capture receives (label,complete_generated_raw) before comparison and must save the whole text before returning. The replay itself reads SOURCE only and performs no publication.

The author and fresh remote replay produced identical 405,015-byte results: 488 loader, 1,010 generator, and 895 integration checks. Fresh replay read 117 unique sources / 29,455,212 bytes. Forty request batches, including 32 multi-request batches, were released in exact reverse order and produced the same whole result. Read/check/dictionary slots are reserved before await; no posthoc sorting or row deletion is used.

Use the bounded manifests for every large lineage and the full edit ledger. Do not whole-fetch a lineage. The current production lineage is 8,517,384 bytes; its aggregate was created once and its complete text verified through ten ordered parts. The 6,556,622-byte ledger has eight complete parts. The entire 19,663,383-byte generation object is stored in exact sections with full property order and whole bytes/SHA/Git reconstruction; its aggregate is not created.

## Preserved corrections

The first guard draft misplaced node-retain/release directly in Saved create/release. Full draft and inverse remain; final predicates bind record_body/binary_saved_release node operations and Saved Storage/Version operations.

The first extension candidate mixed Git storage locators with exact two-field physical identities. The corrected extension retains both separately and leaves the strict original Python comparisons intact. Its complete prior candidate roster, changed texts, old lineage, and one-edit generator inverse remain.

Two reviewer-only failures are retained: guessed warning helper names and an assumption that all nine unchanged historical sources had separate changed-source dictionary entries. The final review uses actual helper names and validates all complete embedded unchanged texts against both contracts. These corrections changed no production text.

## Qualification

This is complete SOURCE integration and replay only. Component word checks were not repeated. No new CPython/native/Torch execution, runtime numerical or lifetime PASS, or nonfinite equivalence is claimed. Root owns publication and actual CI. The original full workflow remains the execution gate.
