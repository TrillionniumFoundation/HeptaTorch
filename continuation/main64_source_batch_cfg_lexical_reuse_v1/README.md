# Scoped lexical reuse for the bound 4400 SOURCE batch

This SOURCE-only component keeps the published 4400 nine-stage batch and adds bounded reuse for four pure lexical functions in two exact CFG modules, plus the separately authored fixed Pool dominators helper. It has not run in CPython or CI. The 600-second deadline is unchanged.

## Actual authority and runtime

- Batch: `f1962edf91e6547b5c60a7f885d5da49db04835f`, 43461 bytes, SHA256 `b754121e90e1c974eb948df01aca4b39f9d65373e65babfe52d81b1f7249d5b8`.
- Input: `0fcc13059ce395802f950a605af5bc6041b50c4b`, 308940 bytes, SHA256 `390a8ec0b252cd32a920b3e0357b0739a0d2fe3f1be57dbd387da16196fb32b1`.
- CFG helper: `79602e773a936481f3710c69b97e50456a61d54c`, 14844 bytes, SHA256 `fab93a7daf4af0a91330e77a02a8b0911c823355fc94362163158c2c4cc4033c`.
- Pool helper remains a1877c24ac4df04b8ed66e7db03fc206f1485af1.
- Runtime union: 1,019 files, 130 Python files, 131,235,027 bytes. All 1,016 retained paths have their original complete identities. Only the old Batch path leaves the runtime; the new Batch and two helpers enter it. The two original empty fixtures retain both exact hashes.

The base is a55fbc/040efa, whose final stage is the actual 70a4 production layer. The complete 70a4 → 5012 → 2025 parent/history chain and its 21-argument stage adapter remain intact. The first eight stages, original fourteen toolchain limits, full independent readback, source82/client14 and all physical, typed, effect, ABI and caller checks remain unchanged. Original 4397 timing observations do not establish a result for this 4400 candidate.

## One loader and separate cache lifetimes

The unchanged A3cc module loader first creates a fresh module and executes the exact admitted bytes. The new scope attaches immediately, before returning it to a caller. The complete source identity is not a claim of authentication for an arbitrary already-mutated module.

There is one A.module assignment. Original 7c05 unit/aggregate reuse uses its unchanged ExactUnitParses class directly, without nesting its loader context manager. CFG caching recognizes only G2802 and Pool G308469. Pool caching is attached only when the lexical attach returned the recognized context; a None result never enters the Pool standalone branch.

The original run and independent read each create and clear a separate scope. Nested finally blocks restore A.module, clear Pool, clear CFG, clear the unchanged unit/aggregate cache, and restore owned live builder parser attributes. Restoration records are weak. Duplicate live modules are not wrapped again, and attributes replaced by other code are not overwritten.

## Cache admission

CFG keys contain the complete exact positional arguments, function kind and fixed module context. Only successful results are saved. Unsupported types, keyword arguments, changed supported dependencies, inactive state or exceeded admission bounds call the original function. Mutable return containers are rebuilt independently, including OrderedDict blocks, parameter and line lists, and nested edge dictionaries and argument lists.

| Pool | Bound |
|---|---:|
| Original unit raw keys | 32 MiB / 128 entries |
| Original aggregate raw keys | 256 MiB / 16 entries |
| CFG bodies, complete input plus frozen UTF8 leaves | 8 MiB / 256 entries |
| CFG tokens, complete input plus frozen UTF8 leaves | 8 MiB / 32,768 entries |
| Single body input | 1 MiB |
| Single token input | 64 KiB |
| Live CFG module handles | 128 |
| Scoped loader bookkeeping | 256 live modules |
| Pool dominators | One latest successful full ordered-graph-and-entry value |

These are admission and charged-content bounds, not measured Python heap bounds. No report, physical fact, parent readback, typed/effect result or complete semantic check is cached. BN's private loader is outside the interception domain.

The final helper fixes the earlier supported-context gaps: len joins all/tuple validation; re._compile code/default state is captured; the re object is checked before accessing its attributes; and helper-owned all/zip calls use fixed private references. Full intermediate sources and reversible literals are retained in the derivation.

## Verification and remaining uncertainty

The new finite author review passed 3317 static checks over 17 whole small files (1909219 bytes). It checks complete forward/inverse transformations, all runtime descriptors, seventeen unchanged complete Batch definitions out of twenty, the actual single-loader interface, fresh returns, supported-context fallbacks and cleanup. The sealed entry has not been invoked by its author and is available for the root's independent replay.

The independent held peer reviewed the final helper, Pool and Batch binding, including the final private all/zip delta. It did not execute Python or the batch and did not review this final READY.

Each lexical hit still performs context checks. That cost can exceed a simple regex operation. Neither a cache hit nor a static call count proves a speedup. Actual 600-second fit, runtime hits, Python RSS, cold-build success and numerical qualification remain pending. This package does not activate a workflow or write a Git ref.
