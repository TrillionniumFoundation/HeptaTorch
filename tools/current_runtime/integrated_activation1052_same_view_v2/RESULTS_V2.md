# Same-view mutation and reforward: actual v2 diagnostic

The complete 24-case run finished, with six Mish cases passing and 18 cases failing across Tanhshrink, Softsign and LogSigmoid. This is evidence of an open native graph-history defect. A diagnostic coordinator exit code of zero means every declared diagnostic case was recorded; it does not mean all native gates passed.

| Independent native | Actual cases | Complete gate passes | Failures | First failing operation |
| --- | ---: | ---: | ---: | --- |
| Tanhshrink 1036 | 6 | 0 | 6 | New-target backward: status 9 |
| Softsign 1034 | 6 | 0 | 6 | New-target backward: status 9 |
| LogSigmoid 1029 | 6 | 0 | 6 | New-target backward: status 9 |
| Mish 1034 with its earlier refresh fix | 6 | 6 | 0 | None |

Each operator covers an overlapping view, a dense singleton view and an empty view, with both immediate reforward and old-backward-before-reforward event orders. The same public input-view handle is reused. All numerical, shape, stride, Storage, Version, retained-gradient alias, release and whole-Owner rollback predicates remain in the gate. Actual pinned Torch decides whether the old graph permits backward or refuses a SavedTensor version mismatch: Tanhshrink's old graph is allowed; the other three operators' old graphs refuse. The new graph is expected to permit backward for every operator.

The source contract is `1e030785922d4b3543e9bf7d7146aa69b1bea1738764af0b5f393d2e736d5ce3`. The actual coordinator job is `1a25fcd4fdd-10ced-3760`, with authoritative succeeded/exit 0, 4,790 stdout bytes, zero stderr bytes, no timeout and both streams completely recorded. All four real oracle workers use the same pool and the same lock serially. Every producer retains the original eleven provenance checks and the complete before/after installed-wheel custody checks.

The first native gate error is written before the terminal owner audit. All 18 failures independently also fail the terminal opcode 53 audit with status 9. Those audit failures remain failures. The captured transports still close and provide their real process exit and EOF records.

## Actual history-order cause

Complete recorded Owner snapshots establish the following order relation after the new forward in the first case of each operator. Native `history_order` reads descriptor offset 632 when nonzero and otherwise offset 320. These are actual decoded values, not node-number estimates.

| Operator | Public view history order | New output history order | Relation |
| --- | ---: | ---: | --- |
| Tanhshrink | 12 | 11 | Parent is later than child |
| Softsign | 8 | 7 | Parent is later than child |
| LogSigmoid | 10 | 8 | Parent is later than child |
| Mish | 7 | 8 | Parent precedes child |

The full physical diagnosis is `v2-first-failure-history-order.json`, SHA256 `6942d1d5dead4437459e020f449c3dd237eb62f831ec9aefc664d882e449562b`; all 84 descriptor words and the live typed tables are retained with the underlying Owner archives. The old graph is redirected to its private pre-mutation history. The affected new forward refreshes the public view too late, after creating the new output. The separate integrated1063 successor adds early refresh; no numerical or lifecycle result is transferred to that successor. It requires its own real cold pair and all 24 cases on the same image.

## Preserved observer failure and explicit derivative

The v1 observer attempted to hash the Owner descriptor dictionary. Its `sha(before)` TypeError is an observer defect, including the six early Mish failures. V2 changes that one hash input to `before["bytes"]`; it retains complete Owner dictionary equality. V2 also records the first gate exception separately from the terminal audit, and records transport completion even when the audit fails. The full byte inverse in `source-derivation.json` restores every original v1 input. The v1 source, incomplete execution, all original frames and its failures are preserved.

The independent resource observer has the same explicit correction in `integrated_activation1052_mixed_resource_v2`. Its original producer and pure reader are byte-identical, its three Owner hashes use raw bytes, and its 15 actual-record OS negative controls pass. Its native resource qualification is still pending.

The committed small evidence contains the exact coordinator report, every case classification, the first failure for each affected operator and the authoritative v2 process receipt. The complete v1/v2 raw archive and independent pure replay are tracked separately. No full PyTorch rewrite or full native qualification is claimed by this diagnostic.
