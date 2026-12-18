# Complete recovered private/training 3379 source

This directory contains one complete source-only HIA aggregate, split into four consecutive byte pieces. Concatenate aggregate.part-0.hepta through aggregate.part-3.hepta in order with no separator. A piece is not an independently parseable HIA module.

The exact aggregate has 3,379 functions and 11,077,742 bytes; SHA-256 c9214eef78282883663fe8b186f5ca98e7905f7ce94ab52ae62365729e40ef2f. Both complete constructions, from private3335 and training3368, produced the same bytes using the published source semantics unchanged. All source order, protected bodies, and other training bodies were preserved.

## Complete verification

The complete hosted audit checked two modules: the 3,379-function core and the independent 18-function original rng03 provider. All 3,397 function nodes, 37,901 call sites, parameter and result types, structure/slot rules, and the entire module-qualified DAG were checked. Maximum original slot: 1,504; unchanged limit: 2,047. The fifteen private roots reach 508 complete nodes. Their full bodies, call instructions and terminal intrinsics are retained; buffer writes and error/Owner side effects are not inferred from effects declarations.

The nine original external ABIs are exact. Same-name private helpers resolve within their own module. Unknown external symbols are rejected. Support is not appended to the aggregate.

The complete 13,440,563-byte ABI result is stored in four JSON byte pieces under reports/private_training3379_v1/hosted-recovery-v1. Join those parts without a separator before parsing. Whole SHA-256: f26f597a1ea5c83514b1113ce3d5f151bee413e2d25a08d6326c5752a9735e6d.

## Restore the five exact parents

restore-parents.json is the complete 409,749-byte restoration capsule. It embeds original parent replacement spans and references exact spans of the final aggregate. It restores private3335, training3368, joint3324, training3271 and common3227 without keeping duplicate large parent sources. The author executed both global and coordinate forwards/inverses, then the independent replay entry, and compared every restored byte to the complete original inputs.

```js
const parents = replayCompactFiveParentRestoration(
  aggregateText, restorationCapsule, identity, exactTextTools
);
```

## Reuse the complete ABI checker for current 3390

The entry in audit-modules.js is:

```js
auditWholeScopedHiaModules(
  aggregateText, { bytes, sha256, functions }, rootNames,
  reviewInputs.receiver_packet, originalStructureChecksText, identity
)
```

For the separately authored current3390 candidate use this exact profile, and pass its thirty-two changed/added function names as rootNames:

```js
{
  bytes: 11114946,
  sha256: "f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0",
  functions: 3390
}
```

The checker requires 3,408 function nodes including the same eighteen-function support module. Every call in the entire source is checked; rootNames selects the detailed closure report. The complete shared 2,509-byte ABI/structure/closure block is unchanged except for its single total-count expression and diagnostic text. The complete source bridge and both block inverses are supplied. The fixed support contract, module resolver, structural checker, slot bound, call types and unknown-symbol rejection remain intact.

## Scope

The source bytes originate in exact hosted-JS reconstruction of fixed137 originals, not an Actions-payload receipt. The independently successful official source run is recorded separately; its inner artifact bytes still require independent receipt before claiming agreement with that run.

This hosted work did not execute the original Python full SSA checker, compiler, native runtime, Torch, existing F64SGD56 or reference108. Native numerical and Owner/Version atomicity qualification remains HOLD. No default runtime, ref or original producer limit was changed by the child. Historical complete reconstruction checkpoints and original fixed inputs are recorded in the author report. This layout publishes one final source plus compact parent restorations.
