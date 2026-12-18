# Fixed factory/entry match-span cache prototype

This package changes one physical iterator-expression line in each of two complete, fixed Python source modules. It optimizes their ordinary Python source-envelope parsing. It does not execute HIA, a compiler, Torch, native tests, a binding reader, or a pair/profile admission.

## Original modules and consumers

The factory module is 15,231 bytes, SHA-256 ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956. The entry module is 18,806 bytes, SHA-256 60ff2cee53811b0c9a6d38f0bf8be87ea38da32fb2d7b8d5fc9e4a69f8e8025d. Complete original bytes and immutable Git provenance are included.

Both functions(raw) implementations consume only match[0], match[1], match.start(), and match.end(). They decode the ASCII name, check every gap and duplicate name, build a fresh ordered dictionary, and reconstruct the complete input. The entry parser also requires exactly 3,485 functions. These operations, their guards, and their order remain in the original body.

The factory's transform, original_static_gates, and main consume these fresh dictionaries. The entry module additionally uses them in entry_inventory, transform, inverse, and main. Those consumers are unchanged. Their dict(old) and later mutations cannot change cached matches, because no returned function dictionary is cached.

## Explicit API

- cache.SpanMatchCache(max_payload=67108864, max_entries=16, max_records=65536)
- derive.derive(kind, original_bytes) -> (candidate_bytes, whole_inverse)
- derive.inverse(kind, candidate_bytes, original_bytes) -> (original_bytes, whole_inverse)
- derive.load_derived(kind, original_bytes, original_absolute_logical_path, cache, module_name) -> (module, whole_inverse)

kind is exactly factory or entry. The loader takes complete original bytes supplied by its caller. It does not skip, replace, or cache caller-owned physical reads, SHA checks, source locks, or admission predicates. The integration owner must bind this complete package and both complete original modules, keep its original read-before/read-after behavior, and pass one explicitly scoped cache instance. No global loader, regex function, or live reader is patched by this package.

## Cache value and lifetime contract

The exact key is (fixed parser tag, complete immutable raw bytes). It is not a digest-only key. Stored values are immutable tuples of absolute start/end integers and group-0/group-1 bytes. A hit returns a fresh iterator of fresh match views. A caller that changes its returned dictionary or a match view cannot mutate the retained immutable records.

A miss is lazy: it advances the original fixed regex iterator only when the original for-loop requests the next match. It records a complete entry only after that iterator is exhausted. Early duplicate/gap failures and explicit early iterator closure therefore cannot force a scan of the remaining input and cannot publish a partial entry. A scanner failure also leaves no entry.

Payload, entry and record limits bound retained state. Disabling or exceeding retention still performs the original scan and every original guard. The charged payload includes complete raw bytes, both group-byte payloads and 16 charged bytes per span record. It is a logical retention metric, not an RSS bound. Single-threaded, non-reentrant use and unchanged cache configuration are required.

This is a value/order contract for the four match operations used by the fixed source. It does not claim general re.Match compatibility, bytes object identity, equality of regex internal cache state, mutated regex globals, arbitrary scanner side effects, helper/scanner exception frames, asynchronous exceptions, or identical MemoryError behavior.

## Whole-source and traceback requirements

The complete fixed source is checked before derivation. Each substitution occupies exactly one physical source line. Replacing the new iterator AST with the original iterator recovers the entire original AST, including locations. The inverse also restores every original byte, definition, order and line count. All other complete definitions remain byte-identical.

The derived module compiles with the original logical filename. Original guard failures remain at their original source lines. Finite controls compare complete traceback strings for original parser failures on misses and with preloaded exact match data. Invalid headers may reject before reaching the cache; reports distinguish that from a real cache hit. Helper/scanner failures are explicitly outside that traceback-equivalence claim.

## Finite observations

source.py creates only the two complete derived modules and their source inverses. controls.py compares ordinary source envelopes, not HIA semantics. It checks acceptance/refusal, complete ordered return bytes, every original guard decision/message/order, complete original failure traces, changed spans, retained dictionaries, mutable-input bypass, capacity/LRU behavior, early iterator termination and real filename/line counterexamples.

Optional timing records inside the finite control compare three interleaved ordinary parser calls on one explicitly synthetic 3,485-function byte envelope. They do not estimate full binding-reader savings or establish the original four-bind/1,200-second/4-GiB gate. No parser result cache is added to a live reader by this package.

The cache budget is per explicitly owned instance. This package does not prove equivalence of different import-loader metadata. Live integration must preserve its original module construction, registration, physical reads and all gates.

## Independent control revision v2

The first desktop finite attempt is retained in full. Its source-inverse stage passed, but its mutable-buffer control compared two retained `re.Match` group values only after mutating their shared `bytearray`; that test did not capture the first observation before mutation. This revision captures complete span/group byte values before and after mutation, compares both with the original scanner, also compares later observations of the retained original/candidate Match objects, and requires exactly two bypass scans with zero retained payload. The cache and both parser derivations are byte-identical to v1. No complete finite-control, full-reader or performance PASS is asserted by preparing this revision.
