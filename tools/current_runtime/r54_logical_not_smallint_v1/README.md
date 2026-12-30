# Small integer logical_not: complete two-function candidate

This repairs the existing HIA opcode 60026 path for UInt8, Int8, Int16 and Int32 (dtype IDs 9 through 12). Only `rankn_logical_not_common_tensor` and `rankn_logical_not_value` in `scan3920v1_08` change. The former adds strict inclusive integer admission; the latter computes logical negation from the complete loaded raw u64 being equal to zero. The original unary command still forwards the same validated node as both operands.

The baseline is the complete actual unified110 index `caf3ef57bee6521ada5a158ee537780b97a6e711`. All 110 members were recovered byte for byte from fixed source material and full inverses. Its runtime is 15,711,275 bytes, SHA256 `1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755`. The candidate runtime is 15,712,899 bytes, SHA256 `a03de6d65f226e790a4113b30f35af6ecbdc0085291753e63b80b2b7ef43e2c1`.

## Production scope

The original mixed-compare admission and both classification functions remain unchanged. The common function's complete 4,879-byte suffix and the value function's original 207-byte fallback, including their block labels, are byte-identical. `COMPLETE_UNCHANGED_BLOCKS.json` contains these complete texts and pins. The added dtype reads use an unchanged seven-function read-only closure.

Exactly three source members change: the aggregate runtime, unit08 and its manifest. The other 107 members remain byte-identical. Counts change from 4470 functions / 44359 blocks / 211317 assignments to 4470 / 44363 / 211338: +4 blocks and +21 assignments. No function, import, dependency edge or ABI is added. The original complete64 builder, 14 limits, SSA, declarations, ABI/effects, aggregate/unit equality and DAG checks actually passed locally for both endpoints.

A concrete original-source counterexample is Int16 raw `0x8000`. Its integer value is -32768, so its logical negation must be false. Original admission rejects this dtype with status 7. Merely admitting it would still route the old value function through its BF16 fallback and misclassify these bits as zero. Both omissions are covered by actual local counterexamples.

## Executed local checks

The unchanged frozen checker interpreted 49 complete typed function bodies and explicitly declared 10 external boundaries. Original HIA metadata, byte load/store, shape/stride, offset and fill bodies executed against concrete memory. Allocation, private/storage lookup, descriptor admission and public result handling remain explicit cuts; these results do not constitute complete Owner execution.

| Check | Actual result |
| --- | --- |
| Old/current admission and sticky errors | 968 cases passed |
| UInt8 and Int8 | All 256 encodings each passed |
| Int16 | All 65,536 encodings passed |
| Int32 | 4,190 fixed boundary/random samples passed |
| Additional raw upper-bit values | 24 passed |
| Original scalar boundaries | 336 passed |
| Complete geometry/offset/fill cases | 104 passed |
| Integer versus original I64 layout relations | 80 passed |
| Original command/version/action/reserved cases | 180 passed |
| Allocation/descriptor/validation/storage failures | 19 passed |
| Complete typed semantic mutants | All 19 rejected |

The value oracle uses `struct.unpack` at each actual integer width and Python logical truth. The original 731-case population is preserved in full: 638 forward and 93 gradient fixtures from five complete original fixture modules. A separate 244-case integer plan uses the original lengths, view/stride/empty/rank64 geometries and signed boundaries. Those 731 and 244 populations are fixture plans; neither has run under Torch/native for this candidate.

Three local alarms remain in the complete process custody: the initial monolithic 210-second run, a 90-second dtype group and a 30-second rank64 case. Completed results were reused exactly, and unfinished cases were continued separately under the original phase 60 CPU / 90 alarm / 95 outer / 1536 MiB bounds. The final aggregator checks the entire unchanged local matrix and all original checker predicates. No source or checker semantics were modified to pass a timeout. The custody contains all 185 original local files, including failures, raw output and process receipts.

## Qualification boundary

The frozen 14-file Python clients contain no logical_not/60026 callable; their string mentions are error advice. This candidate repairs the existing production HIA wire entry used by `tests/rankn_logical_not_v2`. It does not add or qualify a Python API.

The baseline image has only 4,096 bytes of headroom below the original 16 MiB ceiling. Candidate machine size, cold65, complete machine/stack decoding, original Torch/native comparisons, complete SOURCE and full Owner qualification remain unbound. No H process was launched and no main/ref was changed for this candidate.

## Reproducibility and custody

The complete forward/reverse function and source edits, complete110 before/after relation, original builder, VM extension inverse, support bodies, original fixtures, final actual result and complete local process custody are immutable Git blobs enumerated by the delivery ledger. `RECOVER_CURRENT110.py` reconstructs the original110. `BUILD_LOGICAL_NOT.py` produced the tested candidate and original64 results. The unchanged checker and the three recorded orchestration/continuation drivers preserve the exact local case matrix.

After an executor reset removed the temporary directory, every published source/result was recovered from Git and checked by complete byte length, SHA256 and Git blob SHA1. `RESTORE_FROZEN_CANDIDATE.py` restored the already-tested candidate to this persistent directory and checked all110 frozen result identities; it did not repeat tests or confer new qualification. The original process strings and integer lexemes remain unchanged in custody.
