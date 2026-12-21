# Complete function merge: typed60202, F64 view/clone, and F32 cumsum AD

This is a SOURCE-only composition component. It replaces three complete HIA definitions and adds four complete helpers. It does not replace a whole source unit, produce a native image, or qualify a new 64-object graph.

## Fixed inputs and preserved behavior

The current unified baseline supplied by Aux still contains the original definitions of `partial_apply_node`, `partial_check_node`, and `u1524_rankn_i64_cumsum_tensor` at the exact offsets in units 43, 44, and 45. Each complete original agrees byte for byte with the common ancestor and with the Cumsum parent. The merged afterimages are exactly the seven final bodies from Cumsum Ready `83ce98bf515827edc43ab226dc0db8bb574ff409`; this component changes none of their instructions.

The typed60202 unit derivation has one changed function, `optimizer_state60202_command`. The F64 view/clone candidate has 37 complete functions. Their names are disjoint from all seven cumsum functions. The merger requires all 38 current afterimages and preserves them in full. In particular, the original Linear validator survives under its explicit alias, and the complete 63291 dispatch and Linear preflight blocks remain byte exact in `f64ad_chain_check`.

The inherited MSE and predecessor branches in `partial_apply_node`, the NLL and predecessor branches in `partial_check_node`, and both existing floating-no-grad and I64 routes in `u1524_rankn_i64_cumsum_tensor` remain complete. Existing Owner, RNG, saved-version, graph, and gradient providers are not replaced by this patch.

## Callable interface

Load the immutable parser and SSA reviewer named in `input.json`, together with the fixed identity helpers. All source reads must verify complete bytes, SHA256, and Git identity.

```js
const T = createStateCopySourceTools(U);
const SSA = createF64ViewCloneSSAReviewer(U);
const M = createTypedViewCumsumFunctionMerge(U, gitBlobSha, T, SSA);
const patch = M.bindPatch(completePatchRaw, completePatchPin);
const changed = patch.apply(unifiedFunctionMap);
// changed.functions is a new function map; the supplied map is unchanged.
// The original map consists of own enumerable name -> complete HIA source rows.
const restored = patch.reverse(changed.functions);
```

The public SOURCE entry is `merge-v2.js`. Bind the complete immutable `complete-function-patch.json` rather than constructing a similar object. Applying the patch requires the exact three beforeimages, all 38 protected current functions, and absence of all four helper names. It refuses reapplication to an already modified map. Reversal requires the exact new bodies and removes only the four added helpers. Every other supplied function remains byte identical, with its order preserved.

The output deliberately carries no whole-image qualification. Aux must apply it while composing the full function map, then recompute the complete 64-unit placement, declarations, module DAG, main and probe external-call counts, and compiler/ELF/stack readback under the unchanged strict external-call limit of less than 32768. Historical standalone Cumsum counts 32760 and 32767 are not asserted for this combined image.

## Source checks actually performed

The complete-source derivation performed 504 checks. The unchanged existing SSA reviewer performed 3557 checks across all seven full functions and all 32 distinct callee ABIs. There are 57 blocks, 309 instructions, and 79 call instructions across these seven bodies; the highest per-function SSA slot is 191. These are properties of the seven source functions, not the eventual image.

Eleven explicit NON_NATIVE refusal scenarios performed 67 assertions against the real merger: stale three-way beforeimage, altered 63291 branch, old F64 view overwrite, old typed60202 overwrite, an already present helper, missing dispatcher, silent reapplication, altered or missing helper during reversal, changed patch bytes, and a getter-valued function-map row. The getter is rejected without evaluation. A complete original unrelated forward function also survives forward and inverse composition.

A fresh replay read 31 complete immutable bodies, 2961248 bytes, and matched the entire 674368-byte source/SSA return. All 67 deterministic control assertions and map proofs matched. Real error stacks from both control invocations were preserved in their respective complete returns; full-stack byte equality is not claimed.

## Boundaries and pending execution

Opcode 193 gains the already-authored first-order tracked F32 route, ranks 0 through 4, with node kind 63290. Tracked F64 remains status 7 in this cumsum route. Untracked F32/F64 and I64 behavior, and the entire original 224-case forward population, are unchanged. The existing independent fixed-Torch/public AD population remains an obligation for the new image; source checks do not substitute for it.

No CPython, HIA compiler, linker, native image, Torch, old run, original log, payload, or ref action was executed by this package. Full graph packing, main/probe budgets, current-image numerical results, public installation, and integrated training qualification remain pending.

## Preserved author errors

The first derivation stopped because its reader incorrectly expected a Git field in embedded original-definition identities whose exact schema is only `bytes` and `sha256`. The full failure and first program are retained. The one-expression correction checks the supplied two-field schema exactly, keeps the complete enclosing blob's three-field identity, and computes a new Git identity for emitted definitions. Its complete before/after and inverse are retained. HIA function bytes were unchanged.

A diagnostic-only metadata projection previously called `.map` on an object-valued pin. That complete diagnostic is retained as history; it never invoked the merger or changed production source.
