# Independent source review of the scoped F32 DAG V2 helpers

Status: **SOURCE review passed for the frozen 14 helpers**. Ordinary backward integration and new execution are outside this review.

The reviewed packet is Git blob `28aad8a8c943bbdda5e64d92322fc5b283d1e204`, 2,819,701 bytes, SHA-256 `f17c5f03150f19f03209bea07e97b81d432d40d11ef2b7bdd8cb10a001b1f96d`. The original whole3394 source is 11,128,797 bytes, SHA-256 `01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103`.

## Completed checks

All four original source parts were fully received in order and hashed as a single stream. All 280 original function byte ranges in the packet were compared exactly, including ranges crossing part boundaries. The complete original rng03 module supplied two independently matched functions; all 14 new names were absent from the 3,394 original declarations. Eight additional complete F64 donor bodies were independently matched in the last original part.

The 296-function scoped source was fully parsed and checked: 4,091 call sites, 1,163 unique internal edges, no missing target and no recursion. All 14 complete typed/SSA/call results equal the author’s frozen results. The seven private and five admission generator outputs equal the full frozen derivations. Ten production function derivations cover 34 exact edits; their two forward and two inverse reconstructions recover every original byte. The one strict u64 subtraction reviewer change and original controls were replayed. No other reviewer branch changes.

The graph helper preflights descriptor416, descends only through selected F32 op25 parents whose identifiers decrease, then validates parents before children while clearing each current marker. Its complete46-function closure has one direct raw writer, putw. Marker writes and the original terror error channel are the only graph mutations. All normal post-write success/failure exits clean the preflight-zero marker prefix and restore the prior error. This conclusion assumes the original valid Owner address layout and normal return; it is not a claim of cleanup after arbitrary malformed-memory traps.

The original 15 graph controls are bound to the exact unchanged46-function closure and original scoped source hash. All12 complete 699,024-byte recorded states were independently reconstructed. Every setup was checked with direct address and handle arithmetic, all actual graph before/after bytes agree, and every recorded coverage block/edge/call exists in the full original source. In the stale Saved control, the same Version handle has Saved snapshot0 and current counter1; graph returns1 and restores the entire Owner. No Saved/Version data is changed by graph validation.

## Boundaries retained

The original report remains FAIL because its subsequent old numeric copy_seed returned0/error7. V2 fixes the admission callee; this source review does not independently execute or inherit the newer numeric result. Old source_instruction differences are invalid because engine.run resets its counter. They are excluded from qualification.

The packet adds independent functions and makes no global replacement. Existing backward source is not overwritten, but the future ordinary57 path must still invoke its Saved freshness predicates and retain error6/10. This graph review does not establish that future integration. Private numeric allocations intentionally change Owner state; their original transactional failure behavior is distinct from graph validation’s marker restoration. Explicit/implicit seed admission remains a caller precondition of copy_seed.

The V2 numeric runner’s two vm.steps-start changes produce four full-source vm.steps occurrences. Its exact complete forward and coordinate inverse pass. An unconditional global inverse is intentionally reported false for that stage. All ten production function double inverses pass. Two reviewer-only assumptions and their corrections are preserved in the JSON; neither changed the candidate.

## Replaying this peer without a HIA VM

Load `review.js` as a function expression and call it to obtain `review`, `bindSources` and `bindDonors`. The report embeds the complete identity and streaming SHA utilities. Each referenced Git blob must be received in full and checked against its byte count and SHA-256.

```js
const api = new Function("return (" + reviewSource + ");")()();
const {identity, utf8} = new Function(report.complete_replay_utilities.identity)();
const streaming = new Function("return (" + report.complete_replay_utilities.streaming_sha256 + ");")()();
const core = api.review(packet, previousPacket, actualControls, identity);
const binding = await api.bindSources(packet, parentIndex, readWholeBlob, identity, utf8, streaming);
const donors = api.bindDonors(packet, await readWholeBlob(parentIndex.parts[3].blob), identity);
```

Compare the complete three results, using key-order-independent object equality, to `complete_core_review_report`, `complete_source_binding_report` and `complete_additional_donor_binding`. readWholeBlob is a read-only callback returning the entire UTF-8 blob; source binding reads one original part at a time and does not join the full11MB aggregate. The core reconstructs complete recorded states and executes only source-generation/type-review JavaScript. It never instantiates the HIA VM or executes Python, native code or Torch.

The report includes all original input locators, full replay code identities, complete derivation/check results, byte-binding receipts and the control-flow assessment. No branch ref or workflow was changed by this peer.
