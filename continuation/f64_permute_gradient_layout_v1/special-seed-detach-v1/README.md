# Special seed: reuse the existing detached descriptor

This is a source candidate for the tagged F64 permutation backward path. It replaces one call inside `f64permute_seed_v1`; it does not establish native or fixed Torch equivalence.

## Exact change

The existing special-seed branch calls `rankndetach3227_previous_detach(state, seed)` instead of `f64seedversion_original_seed(state, seed, seed)`. The original low-rank detach implementation is already present in canonical unit 33. It creates a fresh noAD descriptor, copies the data pointer and strides, sets the F64 base to the new descriptor, and uses the original `bind_alias` to retain the seed's Storage and Version. It does not retain the seed node or copy its history or gradient binding.

The ordinary seed predicate and its return of the original handle remain byte-identical. All code outside the one changed call, the other four Version helpers, all four changed original-function objects, the parent overlap guard, and the existing layout/cycle/Owner guards remain unchanged.

The helper still has 6 blocks, 47 SSA declarations and 10 direct calls. No function is added. The new call has the original `(mutbuf,u64)->u64` ABI. The complete64 constructor must regenerate the affected unit's exact imports and ordering; no global external-call count is asserted here.

## Reproduce the finite source construction

Load the exact four files in `fixed-input.json.dependencies` as complete UTF-8 strings in `B[blob_sha]`. Evaluate `derive-special-seed-detach.js`, then call:

```js
deriveSpecialSeedDetach(JSON.parse(fixedInputRaw), B, H)
```

`H.identity(raw)` must return the Git blob SHA-1, UTF-8 byte count and SHA-256. Encode the return as `JSON.stringify(result, null, 2) + "\n"`. The saved-input replay produces all 750,685 bytes of `complete-forward-inverse.json` exactly. Its 453 finite checks cover fixed identities, the exact one-call replacement, complete function/component inverses, the original structure-check procedure, ABI and preservation of the other eight functions. They do not execute HIA, CPython or Torch.

## Lifecycle and fixed upstream basis

`complete-detach-lifetime-and-upstream-basis.json` contains 39 complete original HIA functions and four complete upstream files from actual wheel source commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.

The original `bind_alias` increments each Storage and Version strong count once. The original eligible-row release decrements each once. The inverse alias retains the fresh detached descriptor; the original seed's history is not part of that reference chain. Existing temporary-descriptor collection and original view-root release remain responsible for reclamation.

The fixed Torch first-gradient path uses the full GradMode/sparse/stealability/layout predicate. It does not simply reject a seed because it requires gradients, has history or has its own gradient binding. Its TensorImpl reference predicate is not equivalent to a Storage reference count. This change preserves the representation needed for sharing without claiming that every case satisfies the upstream predicate at runtime.

## Remaining qualification

Use the unchanged 16-case de92 suite and 667609 plan to observe two fresh fixed Torch processes. Preserve all raw outcomes, including exceptions. Compose this successor with the retained-layout parent at the function level, preserving the retained changes in unit 32 and unit 41. Build two cold candidate images and run the unchanged original54 comparison plus the separate16 observations. Until those run, numerical, Version, Saved and complete Owner cleanup equivalence remain unqualified.

No Git ref, canonical source, original54 case, comparator, test suite or native receipt is modified by this package.
