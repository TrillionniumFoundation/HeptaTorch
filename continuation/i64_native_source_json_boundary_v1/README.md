# Exact SOURCE JSON boundary for arithmetic and scalar native readers

This independent successor repairs one serialization mismatch in two native workers. It does not change HIA, the public client14, the fixed Torch references, native operations, Owner checks, transport, or stopped native readers.

## Cause and strict repair

The fixed original arithmetic and scalar SOURCE producers require their changed AST key to be exactly `("heptatorch/_tensor.py", "Tensor", "_binary", ())`. Their returned `changed_callable=list(changed[0])` converts the outer tuple only. Its fourth item remains an empty tuple. JSON serialization preserves the value as an empty array, and the original utility's type-strict `same` correctly rejects an in-memory tuple compared with that saved array.

The new `serialized_source_derivation` requires the complete exact four-item key and an actual empty tuple at that one slot. It serializes the complete original SOURCE value, decodes it, and requires strict equality with a shallow copy in which only that slot is changed to an empty list. It also requires complete encoded byte equality. Any other tuple conversion, dictionary-key conversion, value change, or type change is rejected.

Both workers invoke this function at their `derive_client` return boundary. Arithmetic also binds the new scalar module for its existing complete-client admission, so its nested `complete_scalar_derivation` reaches the same boundary. The original SOURCE producers remain unchanged. A new execution is required; old failed reports are retained as failures and are not granted qualification.

## Exact retained scope

Arithmetic retains all 33 actions, 11 cases, 89 Owner captures, 15 legacy opcode103 operations and 18 rankN opcode150 operations. Scalar retains all 462 primary actions, two original malformed atomic frames, two immediate recoveries, 77 cases, 854 Owner captures, and 464 released temporary literals.

All original native run/read, input/admission, Owner, transport and plan functions except the small derive return are whole-byte preserved. There are 16 unchanged original functions in arithmetic and 15 in scalar. The existing encoder/parser SOURCE rows remain 49 (34 positive, 15 negative) and 483 (465 positive, 18 negative).

Each original `source_controls(A, reader, repository)` entry now also executes a separate 11-control boundary group. Its positive control calls the complete original worker derivation and complete successor derivation, compares all client14 bytes, input and source-path lists, complete serialized SOURCE bytes and complete decoded values. Six negatives call the real new boundary function. Four negatives retain strict whole-value comparison for a missing field, an altered callable, bool-to-int and int-to-float substitutions. The complete shared SOURCE observations are retained in the additive result. These are SOURCE controls, with no native or Torch qualification.

## Integration

The two native input files bind their new workers and keep every original dependency. Keep the two old worker paths available: the new SOURCE controls execute their fixed complete derivations.

Update the arithmetic and scalar worker/input roles from `complete-derivation.json.workflow_integration`. Add `source_identity_boundary_total: 11` to each family's existing `source_expectation`; keep every old key, status and 49/483 population. The current workflow reader already checks declared SOURCE expectation fields, all original format rows and complete JSON stability. No reader or bridge change is needed for this serialization fix.

The root agent independently owns the comparison report-size repair. The workflow integration record is a finite patch description against fixed input c1ef15477dbe2f6727e87f8aa50bf1a24eed2abf, not a replacement workflow. Merge both changes before generating the current workflow input and exact checkout. No refs, workflow dispatch or logs were accessed by this package.

## Reproducible construction review

Call `reviewSourceJSONBoundary(input, wholeRead, identity)` from `review_complete.js` using `review-input.json`. The reviewer reads complete fixed before/after files, replays every code literal and every JSON operation forwards and backwards, checks the full unchanged function roster, verifies dependency additions and native contracts, and checks the exact original nested-tuple producer and unchanged type-strict comparison.

Hosted construction replay completed 275 checks over 16 whole files and 637,467 bytes. This is not execution of CPython, the SOURCE controls, HIA, Torch, or native Owner observation. Those remain pending the actual combined workflow.
