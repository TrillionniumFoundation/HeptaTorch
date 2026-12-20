# Zeroed owner-slot birth and matching lookup for NG3951

This packet establishes a conditional source contract for the actual HIA
`so_slot_new`, `so_slot_available`, handle encoding and slot lookup.
It contains the complete frozen producer and independent-review records,
including the first failed lookup check and its exact correction.
The source proof does not execute the native runtime or PyTorch.

## Complete source basis

The projected runtime is 11,882,484 bytes with SHA-256
`0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`.
The full aggregate is pinned by
`7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235`.
All 31 complete compiled units and their manifest are preserved.
Every one of the 3,747 projected bodies must equal its linked compiled body.

The proof checks complete SSA types and all source blocks. It uses explicit
entry/loop cutpoints with the existing 200,000-state and 12,000-instruction
projection limits. The original source gate and its 4,096-step / 128-depth
GuardVM limits are unchanged. The complete earlier projector and all four
cutpoint-extension edits are retained; restoration reverses the whole edits
and checks the exact preceding source bytes.

## Contract and induction

For a stable valid owner with 4 <= S <= 65,536 slots and family K in 1..8,
the two scans start at index 1. Each has exactly four loop cases:

- index > S returns zero without a write;
- an occupied row advances to index + 1 without a write;
- an inactive row with exhausted generation advances without a write;
- an inactive row with generation < 2^32 - 1 is eligible.

The same eligibility predicate occurs in availability and allocation.
On a continuing edge, S + 1 - index decreases by one; the successor index
is at most S + 1, so it cannot wrap. The bounded loop follows from those
source transitions without raising or bypassing a source-gate budget.

Availability returns one on the eligible case. Allocation clears the entire
64-byte row, writes generation + 1 into bytes [0,8), writes one into [8,16),
and returns the encoded handle. Every byte in [16,64) is therefore zero on
successful completion. Under exclusive mutation, if relevant owner bytes
remain unchanged after availability succeeds, the subsequent allocation
finds the same first eligible row.

The exact row formula is
`128 + 64 * ((K - 1) * S + index - 1)`, relative to the owner metadata
base. For 1 <= index <= S, its row ordinal lies in
[(K - 1)*S, K*S - 1]. These family intervals are disjoint, adjacent and
partition [0,8*S); different row ordinals have disjoint 64-byte intervals.
The complete slot table ends at 128 + 512*S, below the data prefix
144 + 552*S. Actual complete row storage and separation from live payloads
remain entry requirements.

The actual handle is
`(generation << 32) | (family << 24) | index`.
All 524,288 family/index combinations are checked; the generation argument
remains symbolic over the complete interval 1..2^32 - 1.
The low word is strictly below 2^32, so the high word recovers the generation,
the family mask recovers K, the 24-bit index mask recovers the index, and the
whole handle is positive and nonwrapping.

Lookup retains all seven explicit rejecting guards and the final expression
`select(live != 1, 0, row)`. The final expression supplies the eighth
success condition. Under the stable owner and the completed birth contract,
lookup of the returned handle and family resolves the same live row.

## Actual executions and controls

The first full successful producer execution exited zero with empty stderr.
It kept all 41 complete input byte/mode/physical identities unchanged.
An independent directory reproduced all 41 inputs, reran the unchanged full
driver, and compared both complete result files byte for byte.

| Complete result | Bytes | SHA-256 |
| --- | ---: | --- |
| Slot source proof | 513,380 | cfd510ab541921c8194850b19c5170eba749ce75eed88b02d05efe80be6e872e |
| Typed source and effect controls | 331,837 | 4888637e1309f06dbc2639e2affb2aec03fbf324a8161ab510d956d1c0483724 |

There are 22 complete typed HIA mutations. They cover short/nonzero/shifted
fills, index initialization and advancement, active-row and exhausted-generation
acceptance, generation decrement, live-word initialization, handle fields and
shifts, slot stride, lookup masks and live predicate, and reversal of the final
select. Two separate expression controls reject post-write generation reads
and reads from another owner. Semantic rejection does not use a source hash gate.

The initial producer attempt failed because its checker treated the final
lookup select as a direct row return. The full failed source, streams and
terminal state remain in the archive. The correction retains the select
and derives its nonzero condition; it changes no HIA runtime body.
A separate discovery projection of `unpack_saved` reached the unchanged
instruction limit and remains a recorded HOLD.

## Restore and replay

From a checkout, run:

~~~sh
python3 -I -S -B tools/current_runtime/successor_admission/owner_slot_birth_ng3951_v1/verify.py --output /absolute/new/slot-review --replay
~~~

The output directory must not exist. The standard-library reader checks
every encoded part, decoded part, full XZ stream, raw tar and original file.
It restores all producer and peer byte/mode records, verifies the projector
inverse, runs the full unchanged source proof with its original 300-second
child deadline, and compares both complete result files against producer and
peer originals. The fresh process streams, terminal state, source identities
and restored physical identities are kept in that directory.

## Remaining obligations

This local result requires a stable admitted owner, valid full row storage,
exclusive mutation and separation of slot metadata from every live descriptor
and payload. It does not yet establish that a particular `storage_capacity`
success supplies the availability premise, that later mutations preserve it,
or that every descriptor field is paired with the corresponding tensor-owner
row. Constructor initialization, alias rebinding, version replacement,
deletion, release, clone and all potentially aliasing writes must be composed.

Global owner induction, source33 admission, original35 qualification and
default-runtime promotion remain false.
