# Complete Sub SOURCE replay check order repair

The original component Ready 03526634613c3975d165f9a5d21d793682afe47f and its 26 downstream production candidates remain unchanged. Root's original replay reproduced all four generated source results and passed all 223 checks, but the check records were appended after concurrent reads completed. The author and Root complete 42,567-byte outputs therefore differed only in the order of 93 check labels. Both original outputs and the complete Root differences are retained.

The corrected replay reserves each original source read's three verification slots before invoking its asynchronous reader. The same predicates fill those exact slots. No completed checks are sorted, omitted or weakened. Exactly three reversible source edits modify only this SOURCE replay wrapper.

The unchanged complete component replay was executed against original source text with two controlled callback schedules. All 25 batches were retained; 13 contained concurrent reads. Reverse-order completion first read 64 remote whole source objects, with the identity source supplied by the fixed input. Forward-order completion reused exactly those verified raw strings. The complete outputs were byte equal: 42,567 bytes, SHA256 c6fccb276056e29bf5e137d82031079481b789b23e59b49777b265879dfa58ef. Both schedules retain all 65 source bindings and 223 original predicates.

The small reviewer checks complete before/after source, three inverses, both full historical results, the full opposite schedules, every original check including duplicate records, and exact preservation of all other result fields. Its 572 checks are SOURCE wrapper evidence. Python, HIA, Torch, application cases, workflow dispatch and refs were not executed or modified.

Full original component replay remains available through replay.js with replay-input.json and a complete raw Git reader. The small review can be reproduced by evaluating reviewer.js as a function and passing parsed review-input.json plus the fixed identity.js factory result. Compare JSON.stringify(result, null, 2) + newline to review-result.json.
