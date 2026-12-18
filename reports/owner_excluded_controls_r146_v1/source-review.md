# Owner source review for the R145 lifecycle controls

The stated source invariants pass. This review checks complete pinned source bodies and an exact byte inverse of the Owner edit. It adds no numerical qualification and does not convert the unconfirmed four-case continuation into a pass.

## Exact Owner change

The current Owner is 21,232 bytes, SHA256 `deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67`. Removing its one 116-byte external declaration, removing the two new blocks totaling 584 bytes, and reversing the 23-byte branch difference reproduces the complete 20,509-byte original Owner with SHA256 `7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806`.

That original pin is the Owner used by the successful independent cold control build. All other Owner bytes, including generator behavior, existing semantic-error handling, ordinary rollback and capacity retry logic, remain byte-identical under this inverse. The successful cold control report separately records that all 28 non-Owner units have identical source, object and stderr bytes on the paired R145 runtime.

## Complete selector read chain

The verifier reads both complete selector helpers and the complete bodies of every transitive callee. The exact closure contains eleven functions:

- `partialempty58_r142_valid`
- `partialempty58_r142_unretained_freed`
- `getr`, `getw`, `dptr`, `tensor_dtype`
- `object_address`, `so_data_base`, `so_slot_at`, `so_slot_lookup`, `so_uget`

Every call resolves inside this closure. Every executable instruction belongs to the explicit read, arithmetic, comparison, branch and return allowlist in `source-review-verifier.js`; there are no stores, allocations, drops or calls to mutation helpers. The broad `effects(read,write,trap)` annotations and `mutbuf` parameter types do not alone establish that fact; the conclusion follows from reading and checking all complete bodies.

The original `entry` executes against the trial Owner before the new selector runs. The selector receives a loan of the original Owner, and that loan ends before either outcome. A selected case drops the trial and returns the original Owner with the original returned response length. An unselected case follows the unchanged commit branch. The selector does not rewrite the response.

## Conditions that keep the scope narrow

| Case | Source condition and resulting branch |
| --- | --- |
| Selected empty freed-root partial58 | Request is exactly one 96-byte opcode58 frame; returned response is exactly 96 bytes with one result, outer status zero, value10, payload32 and payload `[10,0,0,14 or 15]`. The original root must match the specified kind and complete unretained, freed F32 descriptor predicates. |
| Retained root | The original public row flags must equal zero to select rollback. A retained root fails that predicate and preserves the ordinary trial commit. |
| Partial traversal already visited a node | The response visited count must equal zero. A nonempty partial result fails that predicate. |
| Multiple commands in one frame | Both exact request extent and command count must match the single-command form. Mixed frames fail those checks. |
| Successful partial backward | The required error value and payload are absent, so the original commit applies. |
| Ordinary backward or seed-shape refusal | The request opcode and success-path conditions do not match the narrow selector. Existing ordinary error behavior remains in place. |
| Other dtype, rank, operation or history form | The original descriptor must match the complete F32, rank-at-most-four, sigmoid/tanh, requires-grad, ownership, cleared Saved, freed and history predicates. Any mismatch declines selection. |

The original entry stops processing subsequent records after an unsuccessful partial58. The first new producer expected a later retention record in four mixed-frame cases; both actual Owners returned the original one-record behavior. The corrected four-case producer preserves the original implementation and observer.

## Evidence boundary

The complete published read-only helper extraction is pinned to its R141 parent in `source-review-inputs.json`. This static review verifies those full bodies; it does not independently re-extract the entire current R145 aggregate while the primary executor is offline. The current Owner and selector helpers are separately pinned.

This review concerns ordinary validated runtime lifecycle semantics. It is not a general proof for arbitrary fabricated Owner buffers. Bounds checks inside one internal helper are not a substitute for the original Owner admission and state invariants.

The first 28-pair run actually ended with 24 passed cases and four producer-expectation failures. Its original 13,394,857-byte report has not yet been completely transported from the offline executor. Corrected session `93768` was launched, but its terminal output and complete report have not been observed. It has not been replayed. These limitations remain open in `continuation-state.json`.

## Reproducible source check

`source-review-verifier.js` and `source-review-inputs.json` were both posted as immutable Git blobs and completely read back before the verifier was evaluated in the functions runtime. `source-review.json` preserves every function hash, call edge, opcode count, inverse size and the review limitations. No Torch process, native process, default promotion or qualification-counter update was performed.
