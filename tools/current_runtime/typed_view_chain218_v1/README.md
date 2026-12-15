# Typed view chains and a two-branch addition, wire 218 — inactive draft

This source extends the exact Bool-repaired 2044-function parent with 29 functions and four narrow delegation wrappers. The resulting 2073-function aggregate has SHA-256 1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c. The 4670-byte wire217 backward implementation, tvjp216 functions, and corrected Bool transpose body remain byte-for-byte unchanged.

## Implemented finite domain

The new entry accepts CPU Half and BF16, ranks 5 through 64, at most 262144 logical elements, and a product of nonzero shape extents at most 262144. A strict nonempty leaf must be contiguous in logical order; strides on size-one axes may differ. A path contains at most eight as-strided view edges. Every immediate parent of an edge must be nonempty and contiguous modulo size-one axes. Each nonempty child must pass the existing conservative nonoverlap predicate, and every visible address must lie within its immediate parent's contiguous visible interval after subtracting that parent's byte offset. Empty final views are supported, but cannot themselves become parents.

There are two backward root forms: a view-only chain, or one real Add node whose two operands are view-only paths ending at the same strict leaf. The two operands must have the same shape and dtype. Broadcasting, multiple Add layers, Add as a view parent, different leaves, overlapping parents, zero strides on nontrivial child axes, and arbitrary general autograd DAGs are outside this first domain.

## Real HIA computation and rounding

View construction stores the immediate parent as the graph edge and the ultimate leaf separately as ViewInfo ownership. It does not flatten the stored graph. Forward Add reads both input layouts and writes a fresh result using the existing typed Half/BF16 arithmetic implementation. Backward follows the stored parent edges. Each local VJP first creates a zero-filled canonical gradient for that parent, then copies seed words to checked addresses relative to the parent's storage offset. This copy is justified only by the admitted contiguous input and nonoverlapping output geometry.

For Add, the implementation finds the first common ancestor of the two view paths, propagates each branch to that ancestor, performs one Half/BF16 addition there, and propagates the shared tail once. Each arithmetic write uses the existing dtype conversion and rounding functions. This is a genuine intermediate gradient merge. It is not two separate calls to the old direct-leaf backward path.

Within this finite injective domain, intermediate view copies introduce no arithmetic rounding. The common-tail address map is injective, so a typed merge followed by that copy has the same per-address sum as copying both branch contributions then merging at the leaf. This reasoning does not establish PyTorch bitwise equivalence; an independent locked-wheel observation remains required, including signed zero and subnormal cases. No intermediate retain_grad interface is claimed.

All explicit seeds, forward operands/results, existing leaf gradients, and newly merged gradients must be finite. Nonfinite inputs and late arithmetic overflow reject the command. The final contribution is bumped to Version 1 and passed to the unchanged wire217 accumulator once per complete backward operation; repeated calls update an existing gradient once. For a nonempty root, the final gradient retains the leaf's singleton strides. For an empty root, it retains canonical strides, following the current verified wire217 contract.

## Ownership and failure behavior

Each edge retains its immediate parent; every differentiable view independently retains the ultimate leaf through ViewInfo. A private intermediate view must keep its real Tensor row, Storage, Version and geometry hold while graph edges retain it. The tensor-row release wrapper adds this one case before delegating to the original body. When the last graph edge disappears, the original release path releases the Tensor row, geometry hold and ultimate-base retain.

The structural validator accepts the existing bounded GC queue representation during release. Construction and backward require both queue words zero along the complete path and require saved view Versions to match their current shared Version. Old descriptor and public-state predicates run first; the new predicates extend them only for the new finite node structures.

Late overflow or allocation failure can occur after temporary work or a leaf-gradient write. Qualification must therefore prove complete native trial/CAS rollback, including all eight Owner tables, allocator counters, graph edges, data, Versions and public identities. This draft does not claim that proof. No host process or numerical product was executed while preparing it.

## Wire records

All records contain eight little-endian u64 words. Wire version is 1.

- View: [218, 1, 1, parent_handle, geometry_offset, geometry_length, 0, 0].
- Add: [218, 1, 2, left_handle, right_handle, 0, 0, 0].
- Backward: [218, 1, 3, root_handle, seed_handle, 0, 0, 0].

Geometry uses the existing complete rank-N wire representation, with absolute Storage element offset. Original wire211 metadata/read/release and wire217 leaf-gradient query/clear remain the accompanying public interfaces. Unsupported creation is rejected by the complete new chain postcondition, including the first edge from a leaf.

## Source identity and validation

Run node compose.js PARENT.hepta NEW_OUTPUT_DIRECTORY to regenerate aggregate.hepta, a full reversible source delta, and a source report. Four old bodies are preserved under dedicated tad218_previous names, with only their declaration names changed. All other 2040 parent bodies remain identical and in the same order. The original parent is reconstructible without trusting a count-only claim.

The included typed-SSA checker validates all new/replaced functions, every block edge and call signature against the full parent map. It is a source-level structural check. It is not the official Python parser or compiler. Current actual status: V8 deterministic generation and typed structural checks passed; formal parser, product SOURCE gate, cold build, independent Torch oracle, native lifetimes, numerical comparison, and atomic rollback are all UNBOUND.

The source contract contains pins of the execution generators and complete HIA bodies. It does not contain its own hash, and the external review binds its complete bytes, avoiding a SHA cycle. Candidate ELF identities must be bound only after a new actual cold build. Original 72/4/12 results are not inherited.

## Explicit next domain boundary

An overlapping immediate parent requires storage-address multiplicity normalization in the as-strided adjoint. Parent logical [2] with stride zero and child [1] with unit seed is such a case: the local parent gradient is [1/2,1/2], not [1,1]. This draft rejects that parent. It does not replace division/rounding with a leaf shortcut. ROOT's separately published rational model is design evidence only; it is not a Torch or HIA result.
