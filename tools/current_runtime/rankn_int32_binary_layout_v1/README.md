# Private Int32 binary byte-stride correction

This is a complete HIA successor of the exact frozen 2375 source. It appends three private functions and changes the single layout callee in the complete Int32 binary tensor function. All original I64 and F32 bodies, the public opcode-150 command, raw arithmetic, constructors, input admission, storage/version ownership, permutation allocation and release remain byte-identical.

## Actual failure and the two width domains

Original run 49657116019, job 152945419113, failed the existing Int32 geometry fixture `generic-needed-byte-2pow63`. The output shape is `[0,262144,262144,65536,256]`. Its required leading element stride is `1152921504606846976`, while the retained native physical Owner reported `262144`.

The old private Int32 caller reused the F32 layout and reorder functions. Reorder calls the current I64 empty-aware permuted-stride function, whose byte accumulator starts at 8. It reaches the signed 64-bit boundary one factor too early for a four-byte tensor. The new private path derives its checked permuted-stride writer from the complete original strict I64 body, using 4 only for byte accumulation and the byte-to-element quotient. Rank, shape, strides, permutation entries and their addresses retain 8-byte words. The byte-capacity predicate remains the original signed-64 positive bound.

The historical strict template is explicitly distinct from the current I64 body. The source ledger binds both full identities. It never substitutes the historical body for the current I64 implementation.

## Four complete source inverses

The three new private functions are the full checked writer, the full F32 reorder and the full F32 layout. The existing Int32 tensor retains all code except its single layout callee. Every edit is recorded with exact occurrence counts, complete original and derived hashes, and reverse offsets. Applying the layer verifies the exact complete 2375 source hash, every original binary/unary function, the complete helper census and private-view admission, all native call arities and SSA, then restores every byte of the original parent.

`patch.py --output REPORT` checks the four source inverses and twelve negative source controls, plus all original binary and unary controls. `patch.py --parent ORIGINAL2375 --parent-functions 2375 --output DIRECTORY` requires the exact full parent source and emits a 2378-function candidate plus its full source proof. The caller must separately reconstruct and admit the complete parent and cold-build the new image.

## Retained limits and required execution

The existing C-byte-2pow64 fixture still exceeds the private positive byte-stride domain and must retain its explicit status-2 refusal and full Owner rollback. Actual Torch accepts that case. This correction therefore leaves the full binary compatibility contract **HOLD**. Broadening that domain requires a separate complete boundary regression; it is not a conclusion of this source layer.

The complete original I64 and Int32 matrices, all fresh pinned Torch observations, both raw replays, every geometry/huge-empty comparison, fixed 56 MiB failures and same-process recoveries, source/Owner/lifetime/refusal checks and full private-oracle custody remain required on the new image. No test expectation is changed by this source package. Source checks and inverse proofs do not qualify runtime behavior or full PyTorch compatibility.
