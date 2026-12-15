# Unified autograd session isolation

This native suite tests transaction boundaries between the two families combined by unified_autograd_v1.

| Committed family | Positive controls |
| --- | --- |
| 217 | Wire217 backward and gradient access; wire218 view construction |
| 220 | Wire220 backward and gradient access; wire221 view construction |

Mixed backward/view frames and commands from the other selected family must return status 7 with the complete Owner pointer, length, and bytes unchanged. Failure while selecting the first family must leave the session unselected. Successful mutating autograd frames commit only family 217 or 220, without a pending bit. Empty gradient observations and no-op clears leave an unselected session neutral.

## Run

~~~bash
python3 -I -S -B tests/unified_autograd_isolation_v1/run.py \
  --binary /absolute/path/to/fresh/heptatorch \
  --output /absolute/path/to/new/isolation-record
~~~

The optional --repository selects another checkout. --case dtype5-rank5-family217 runs one diagnostic case and cannot report complete8: true.

Eight fresh sessions cover Half/BFloat16, ranks 5/64, and each selected family. Every session executes two successful backward operations and a successful modern view. Each family has actual positive controls; foreign refusal is not inferred from malformed requests or invalid handles.

## Fixtures and rejected transactions

Neutral opcodes 147, 202 and 211 create a contiguous four-element leaf, a positive noncontiguous view, and a separate seed with offset one and stride two. Rank 64 uses a noncanonical singleton stride. The leaf has offset zero and exact storage extent, placing the fixture inside both original leaf and strict chain domains. A modern contiguous child uses absolute offset one.

The logical seed is exactly [1/2, -1/4]. Actual gradient bytes and complete metadata must match its scatter after the first backward and its exact double after the second. Source/seed physical bytes, geometry, flags and Versions stay unchanged.

Each session checks 25 refused frames with complete Owner equality:

- Before selection: each family's real backward and view construction followed by a late invalid command; allocation followed by a late backward failure; and failed first commands.
- Mixed backward and mixed view frames in both orders, including neutral-allocation prefixes.
- After selection: same-family backward, clear, or allocation-plus-backward followed by late failure.
- Foreign backward/view, mixed backward in both orders, and neutral allocation followed by foreign backward.
- Foreign gradient query after clearing the real binding.
- Foreign backward/view on a new unbound leaf after all original tensors have been released.

That final graph prevents foreign refusal from being explained by an earlier gradient representation. A modern view from the selected family must still succeed on the new leaf.

The committed family word at byte offset 4088 is checked after every frame. Pending selectors must never escape. Both graphs are released in each session; all eight Owner tables must contain only the explicitly accounted descriptor arena pages. The selected family persists across complete Tensor reclamation and subsequent neutral construction.

## Empty gradient operations stay neutral

Each session performs six complete-Owner read-only checks while unselected: empty gradient get and no-op clear through each of 217, 220 and 221. Their returned values are respectively zero and one; every Owner byte and the zero selector must remain unchanged.

Three additional successful frames allocate a real neutral Tensor before querying an empty gradient, one per API. Those neutral allocations must not make the empty query select a family. The additional Tensor is then released while the selector remains zero.

A compound successful frame executes empty get, empty clear, real backward and real gradient publication in order. It must commit the selected family because the backward actually changed the graph's gradient binding. This covers both neutral prefixes and a final gradient query in the same mutating frame.

The complete suite therefore includes 48 empty-get/clear read-only checks, 24 neutral-allocation prefixes, and 8 compound selection frames in addition to its refusal controls.

## Distinct public ownership contracts

Wire217 gradient access acquires an additional public wrapper when the gradient is already public. The suite verifies the exact single-word public-count increment, releases that extra wrapper, and requires every Owner byte to return to its previous value. Both wrappers name the same real gradient.

Wire220 repeated gradient publication is read-only, and the suite checks complete Owner byte equality. A held public gradient survives clearing the leaf binding in either family. These distinct contracts are preserved. The initial prototype's incorrect assumption that wire217 access was read-only was corrected in the test; the runtime was not changed.

## Actual execution and regression evidence

The exact same final runner was executed against the original 2185, corrected 2185, pre-repeat-guard 2191, and final repeat-guard 2191 binaries:

| Executable | Native result |
| --- | --- |
| Original 2185, SHA-256 98dae4c747c642b4932366d1e0a169a8e35e5f9427400dd3b8a635ec56b27d32 | Expected regression failure: an empty wire217 gradient query changed the selector from 0 to 217 |
| Corrected 2185, SHA-256 64cb3046131ba3bcf62d4493d570c747fa836c3dfaef99ca8144a0b58c79d6c6 | Complete suite passed |
| Pre-repeat-guard 2191, SHA-256 921fb218c9dd28708f8a69d08c3923a009a7fce0188e426194ca8f539e3d819c | Complete isolation suite passed; the separate repeat gate later found an extreme-factor error |
| Final repeat-guard 2191, SHA-256 7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18 | Complete isolation suite passed |

The failure record preserves the complete Owner both before and after the failed read-only assertion. Both images contain 699024 bytes. Their only changed byte is offset 4088, proving the selector write directly. The old executable is not reported as passing the strengthened gate.

Each corrected executable reports PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION with complete8: true:

- 8 cases and 536 actual native frames.
- 200 complete-Owner refused transactions.
- 48 empty-gradient get/clear checks that preserve neutral state.
- 24 successful neutral-allocation-plus-empty-query frames.
- 8 compound successful selection frames.
- 16 committed backward operations with raw16 numerical checks.
- 8 modern-view positive controls and 16 complete graph reclamations.
- 8 balanced wire217 public-wrapper acquire/release pairs.

The records directory preserves the original failing and all three passing isolation reports and compressed archives of their complete native records. The final guard run uses source SHA-256 e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d; this added repeat factor validation without changing this runner or its expectations. receipt.json binds those reports, archives and the identical runner by length and SHA-256. Archives include request/response frames, complete compressed Owner observations, per-case calls and events, and producer copies. They do not embed the executable or replace a fresh cold build.

This implementation-specific protocol regression does not run Torch, replay the original 44/30 qualification, or provide a positive control for opcode168. It does not establish cross-family graph interoperability or completion of the PyTorch contract. Those limits are explicit report fields.

## Dependencies and evidence

Only Python's standard library and the supplied executable are needed. The runner reuses transport/session methods, assertion helpers and the physical descriptor decoder from tests/typed_backward_branching_v1/{run.py,scenarios.py}. The original wire/protocol.py, wire/owner_client.py, observer.py and arena.py beneath tests/typed_view_vjp_common_v1/original are verified using that runner's fixed SHA-256 pins.

The executable, producer, borrowed modules and pinned dependencies are verified before and after execution. Producer files are copied into the output record. Exact case counts and each case's refusal denominator are checked before a complete pass can be emitted.
