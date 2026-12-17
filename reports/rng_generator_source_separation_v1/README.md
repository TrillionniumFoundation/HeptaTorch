# RNG and generator buffer separation: fixed-source lemmas

This package proves buffer-origin facts and records conditional address lemmas for six complete functions in canonical800 and actual2831. It is a source analysis. It does not execute HIA, a compiled tensor runtime, or Torch, and it does not establish the complete original 0..119 command noninterference theorem.

## Actual source check

The independent desktop process `1a283d7f31c-774e-1d1e` exited 0 with complete stdout and stderr EOF, 514 stdout bytes, and zero stderr bytes. Its complete 254,229-byte report has SHA256 `b5d278917b7dea130255a21daafb250675a84a65c0ebc34c3d1cf9766efb5cc0`. The analysis took 7.568139138165861 seconds and observed maximum RSS 117,600 KiB. All original inputs were reread and remained byte-identical.

The linked tensor-entry closure contains 797 functions for canonical800 and 2,681 for actual2831. Both include 16 support functions. All imports resolve explicitly. The six requested function bodies are byte-identical between the two aggregates.

Aggregate and support functions use separate namespaces. In particular, support `getw`, `get4`, `putw`, and `put4` are raw scratch helpers. They are not replaced by the aggregate's tagged-address helpers with the same names. All 73 support call sites in the actual tensor-entry closure propagate the writable role `SCRATCH`; all five support raw store sites have that role. The pure scalar unit and rounding exports have no writable-buffer parameters.

All 15 direct calls to `rng_load_scratch` or `rng_save_scratch` preserve the argument roles `STATE, SCRATCH`. The complete address forwarding graph contains 24 checked call sites in each aggregate, including distribution and dropout helpers outside `rng_command`. Every terminal address producer is either `rng_object` or `alloc(5056)`. The checker verifies that each producer dominates its forwarding/use call and that fixing its return value to zero makes that use block unreachable. Unknown scalar producers, imports, or buffer origins fail the check.

## Six writer roles and ranges

Ranges below are half-open byte intervals. `H` is the tagged heap base, `off` a validated private Storage offset, `q` the response-record offset, and `k` a generator-record index.

| Complete function | Actual destination role and range | Separation from tensor core [4088,4096) |
| --- | --- | --- |
| `rng_load_scratch` | `SCRATCH[0,5056)` | Its live backing owner differs from the tensor transaction owner. Numeric offset 4088 inside scratch is irrelevant to the state address. |
| `rng_save_scratch` | `STATE[H+off,H+off+5056)` | A nonzero tagged private Hold/Storage address under the extent invariant. |
| `rng_command` | The direct copy is `OUTPUT[q+32,q+5088)`; four response-word writes cover `OUTPUT[q,q+32)`. | Output is separate from the transaction state. State mutations through other callees retain separate proof obligations. |
| `cg_read` | Output payload starts at 64; seed is 8 bytes, RNG snapshot 5056 bytes, raw read is its admitted length. | Unreachable from tensor entry. Its output buffer is not tensor state. |
| `cg_initialize` | A new generator Owner: header, whole previous/new Owner clone, or one moved 5088-byte record. | Unreachable from tensor entry. These intervals can include numeric offset 4088 in a generator Owner, so range exclusion alone would be false. |
| `cg_apply` | Scratch `[0,5056)`, generator record header `[64+5088k,96+5088k)`, generator payload `[96+5088k,5152+5088k)`, and output words. | Unreachable from tensor entry. Generator-owner writes must not be classified as tensor-core writes. |

The complete graph also excludes support `cg_putw` and `rng_error` from tensor entry. No branch pruning by opcode was needed for the buffer-role closure. Therefore the graph result applies in particular to admitted original tensor requests using opcodes 0..119.

## Why scratch and state are separate

The actual `owners.hepta` wrapper allocates scratch with `buffer.try_new(5056)` in `tensor_step`. It borrows that new owner as the fourth argument of `step_impl`. The scratch loan remains live until `step_impl` returns; only then is its loan ended and its owner dropped.

`step_impl` obtains each transaction owner from `make_trial`, whose separate `buffer.try_new(object_size(slots,pool))` creates the new trial. The exact buffer-origin fixed point follows the trial borrow into entry argument 2 and the unchanged scratch loan into argument 3, including retry backedges. The output loan is forwarded independently as argument 1.

This relies on the HIA primitive contract that successful fresh allocations are disjoint from all still-live owners/loans, and that ownership and borrowing rules are obeyed. It is not an audit of an allocator implementation or a proof for hostile foreign callers that alias entry arguments.

For an empty Owner, a valid tensor-frame magic differs from the generator-request magic, selecting `tensor_step`. For an observer-valid committed tensor Owner, word 0 is transient-zero and cannot equal the generator-owner magic. The wrapper also checks the tensor core/backing magic. Invalid or mixed generator/tensor Owner inputs are not included in that premise.

## Tagged private Storage address

The original Owner observer requires `0 < slots <= 65536`, `0 < pool <= 2^30`, both powers of two, and exact total length:

`owner_length = 139264 + 144 + 552*slots + pool`.

For a private region it checks a tagged address, `off <= pool`, and `size <= pool-off`. A live generator record refers to a private kind-6 Hold whose kind-2 Storage has exactly 5056 requested bytes and a live, unexpired identity. Storage extents are aligned and the allocated/free extents partition the pool.

The source chain is explicit: `rng_object` resolves kind 7, reads its Hold token at row offset 16, calls `private_hold(...,5056)`, and rejects zero. `private_hold` verifies kind 6/private flag and a live kind-2 Storage, checks requested bytes, and returns `2^63 + Storage.offset`. `terror` returns zero. The other producer `alloc(5056)` uses `so_extent_allocate`, stores the Storage/hold records, and returns the same tagged offset representation.

For allocation, 5056 is already aligned to 16. A selected free extent must have at least 5056 bytes. The allocator returns `off+1`, removing an exact fit or advancing/shrinking the free extent by 5056. Given the original free-extent bound, all these arithmetic operations fit. `alloc` then subtracts 1 and adds the tag.

`object_address` maps a tagged value to:

`H+off`, where `H = 139264 + 144 + 552*slots`.

Thus `139960 <= H <= 36315280`, and the entire Owner ends no later than 1,110,057,104. A 5056-byte valid private region stays inside that Owner, with no u64 wrap, and begins above 4096. The helper's generic untagged branch can address core memory; the nonzero producer and tag/extent premises are indispensable.

**Remaining inductive obligation:** the whole-command proof must show that allocator/table writers preserve live Storage and free-extent invariants before each bridge call. `private_hold` and `object_address` do not independently rescan the complete pool partition. This package deliberately keeps that requirement open rather than interpreting an end-of-command snapshot check as a proof of every intermediate state.

## Support write bounds

The complete pinned support bodies give these ranges. Seeding and restoration clear 632 words, covering `[0,5056)`. MT words occupy `[24,5016)`. Refresh writes guarded indices 0..226, 227..622, and the final index 623; header updates are `[8,12)` and `[16,24)`. Restore's optional caches/flags end at 5032, 5044, 5052, and 5056. `rng_next64` only calls `rng_next`. These are guarded-induction source lemmas bound to complete source hashes, not arbitrary-input native execution results.

## Complete writer census correction

The historical 23-function census is preserved at its exact 10,549 bytes and SHA256 `35b0a4e925f5ccaf926e45985b71032d8f9bdea03c6d699ec193fd4c511f50ae`. After the workspace reset, deterministic reconstruction from the same aggregate matched that entire old digest. It includes store/copy_range/fill_range, but omits seven `buffer.move_within` sites in four additional functions: `rng_clone_object`, `optimizer_add_group`, `owned_adam_add_group`, and `tosgd_add_group`. Including move_within gives 27 current direct-writer functions. Root's whole-writer proof must include them.

The official HIA implementation at Hepta commit `0ca4420df08f2223a8b8a8bcf83363d0ab7729d1` fixes the move ABI as `(owner, destination, source, size)`: the destination offset is operand 1, source offset operand 2, length operand 3. Its runtime branch checks both starts and both remaining lengths before any write and preserves overlap-safe memmove semantics. The independent bulk oracle uses the same ordering. See `move-within-contract.json` for exact source identities and all seven actual instructions.

The desktop report's `source_delta` string says “nonexistent fill”; the precise meaning is **unused in these pinned inputs**. `buffer.fill` is a valid HIA v2 opcode. The actual fixed-source census contains store, copy_range, fill_range, and move_within. The report is retained unchanged; this wording correction changes no role analysis or source identity. The checker is not advertised as a complete future-schema instruction-effect verifier.

## Negative controls and recovery history

Six in-memory source mutations were independently rejected: unresolved support import; seeding state instead of scratch; copying into state instead of scratch; inverted allocation-zero guard; borrowing the existing state as scratch; and making a generator copy reachable from tensor entry. Each mutation has a whole-source inverse check. The test calls the analyzers below fixed-source admission so that rejection cannot be attributed only to a changed source hash. All original files remained unchanged.

The original local source-only v4 run exited 0 before the workspace reset, but its complete report was not exported. `observed-v4-before-offline.json` preserves only the faithfully observed terminal summary, with this limit explicit. The checker was recovered from the original tool patch text, retained as Git blob `be17c785c544f5c0309663b5d8a654e5d74c40ba`, and then changed only to include the four actual buffer-write operations in its set. The new complete desktop report is an independent run, not a reconstruction of the lost report. Exact H process response strings are preserved without parsing and reserializing their u64 metadata.

## Reuse

Import `check.py` and call `prove(inputs, support_directory)` with all six exact byte inputs. Unknown imports, unsupported buffer production, unresolved provenance, mixed support-write roles, generator reachability, failed zero-path guards, or input hash changes are rejected. The returned address facts must be combined with the listed ownership and invariant-preservation conditions and separate proofs for the remaining state writers.
