# Independent review: Owner mismatch fusion v1

This directory freezes an independent source-level review of the exact candidate ledger `0006e19004bcb74a4969e921703a13897e71224f`. The review passed in the JavaScript V8 tool environment. Root remains the sole main/ref writer.

## Exact subject

The candidate replaces only `life_owner_scan` inside `native_f32_graph_external_owner_r46_v1`, in the complete unit27 source. Five reversible edits reduce the complete function from 173 to 168 assignments and unit27 from 8174 to 8169. Its source bytes decrease from 707503 to 707149.

`INPUTS.json` lists every full Git input with Git blob identity, byte length and SHA-256. All twelve candidate payloads, totaling 2393854 bytes, were fetched and verified as entire UTF-8 strings. The complete 826045-byte producer proof was read, and its complete checker was actually replayed. Every returned proof field matched after excluding only the producer's recorded `actual_V8_elapsed_seconds`. That replay took 7472 ms.

## New independent checks

`CHECK_INDEPENDENT_ROBDD.js` is a separate implementation. It parses all 254 unit signatures and checks the whole unit replacement, all 1739 ordered call occurrences (1105 imported calls), complete export/import declarations, and every original source budget. It parses all 18 target blocks, checks SSA locality, types, call signatures, every CFG edge and return, and reachability. All 115 other defined bodies and all 17 other target blocks must remain byte-identical. Exactly five removed SSA definitions have no surviving references.

The predicate proof uses a reduced ordered binary decision diagram over 128 independent input bits, one for every bit of sixteen ordered byte results. It independently constructs the specification as the two little-endian 64-bit words 1 and 63325. Both versions and that specification reduce to the same 128-node decision chain. This covers the entire 2^128 bit domain; it is not an extrapolation from finite cases.

The reviewer independently specifies and compares all 18 observable events: address call at cursor+304; eight byte reads at physical pointer+0 through+7; address call at cursor+40; eight corresponding byte reads. Both opaque return values remain unrestricted. Addresses and outgoing integers use modulo2^64 arithmetic. The exact complete state passed to both exits is checked: the lease edge preserves all eight block values; the loop edge increments index by1 and cursor by672, preserving the other six.

The first-trap argument is an induction on identical ordered call/load events. Intervening pure operations are total. Thus, for the same opaque effect transition relation, both versions have the same effect state before every event, the same first exceptional event if any, and the same complete exit state on success. This admits aliases, correlated reads and effects from address calls.

A separate concrete interpreter performed 217 full-state comparisons: the positive tuple, all-zero/all-one values, all 128 one-bit changes, all 18 first-effect-trap positions with both matching and nonmatching values, all 16 truncated-buffer positions, fifteen overlapping-pointer layouts, three wrapping-address layouts, seven 64-bit boundary values across all integer inputs with both branch outcomes, and address-call writes to memory. Full concrete exemplars and per-case outcome pins are in the report.

All seven complete mutated sources were parsed independently and rejected. The reviewer re-executed their actual counterexamples using only the producer's witness input bytes; the producer's stored expected outcomes were not used as an oracle. A changed final read address is rejected by the event comparison even when its abstract load-ordinal predicate remains equal.

The new reviewer completed successfully on its first execution in 5149 ms. Those milliseconds measure this checker, not runtime performance.

## Reproduction

The JavaScript files each contain one function expression. The checker is pure with respect to its six raw string inputs and a byte-pinning function. `HASH_BYTES.js` supplies a portable UTF-8 byte encoder, SHA-256 byte pinning, and functional Git blob identity. Its functional checks include the standard SHA-256 value for `abc`, the Git identity of the empty blob, and exact whole pins for all twelve inputs.

Load the exact files and all source strings identified by `INPUTS.json`; reject every byte/hash/Git mismatch. Then evaluate the pinned functions in a trusted JavaScript environment:

```js
const hash = eval("(" + hashSource + ")")();
const check = eval("(" + independentReviewerSource + ")");
const report = check({
  relation: rawByGit["6be6ec0f0e9d70097faa3d0378707cf7cc08cb2e"],
  before_unit: rawByGit["49d6856fb9736f08568e9148782e678c2f04c887"],
  after_unit: rawByGit["82deeb877312b20f848f129b6c37daebfc8bbb95"],
  builder: rawByGit["bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"],
  profile: rawByGit["9cfbc607071d74ae8b45c7675df018d7e156109b"],
  producer_proof: rawByGit["686dd27d2c82d498e3f7c1984d7c185e7e43aba5"]
}, hash.pin);
```

The returned report is deterministic. `ACTUAL_V8_EXECUTION.json` separately records observed durations and actual execution scope. The original checker can be invoked with the same source inputs (the extra producer proof input is unused by that checker); compare its entire returned JSON structure against the pinned original proof, omitting only the original top-level elapsed-seconds field.

## Admission boundary

This is a source transformation review. It makes no Python execution, native execution, whole395 VM rerun, lowering, object/link/image/stack admission, native performance, machine qualification, production registry admission, or complete PyTorch rewrite claim.

All fourteen original limits remain exactly unchanged. Seven source-dependent rows pass; the seven object/machine/stack rows are explicitly recorded as unexecuted in the report. The source gate does not silently promote these pending rows to a pass. This review changed no production default, registry, workflow, remote ref, or original acceptance limit.

The decisive evidence is the new executable reviewer plus its actual complete result; the copied producer report is not treated as the independent review itself.
