# Tracked view seeds: cumulative source scope

This increment applies to the complete V22 source and changes only
`r41_rankn_external_seed_valid`. All other 3,963 complete function bodies,
all function signatures, all 42 unit placements, the full module dependency
graph, and every fixed compiler limit remain unchanged.

## Exact admission change

The preceding validator first called the complete `rankn_descriptor_valid`
and then imposed an additional leaf-only condition. That second condition
rejected valid tracked view seeds.

Exactly three literal hunks are taken from the
[original tracked-view seed delta](https://github.com/TrillionniumFoundation/HeptaTorch/blob/3540494fe335c69f8065d7a712a98e5c7018bcae/tools/current_runtime/f64_tracked_view_seed_r40_v1/SOURCE_DELTA.json).
They remove five descriptor-word reads and the extra leaf-only predicate.
The complete function and complete aggregate both have exact byte inverses.

Complete descriptor validation still precedes admission. Dtype, rank 5
through 64, positive public-reference count, live Version, and external
scratch-zero checks remain. The final `r41_rankn_seed_layout_valid` call is
retained byte for byte. The older constant-success layout implementation is
not imported. Target-shape and logical finite-value checks are unchanged.

The F32 fallback, gradient capture, actual-stride reduction, accumulation,
graph collection, release, self-multiply, and Saved Version functions are
among the unchanged complete bodies.

## Measured source proof

| Item | Before | After |
|---|---:|---:|
| Complete validator bytes | 3109 | 2226 |
| Functions | 3964 | 3964 |
| Units | 42 | 42 |
| Instructions | 183386 | 183362 |
| External calls | 32068 | 32063 |
| Free external-call entries | 700 | 705 |

All five removed calls are `getw`; retained calls keep their original
order. All 3,964 SSA namespaces and the original resource limits were
checked. The actual static-package proof compared every one of the 46
source/tool files after forward application and again after reversal:
`build/v23-view-seed-static-proof/report.json`, SHA-256
`97a623c75c72b19945943cd655d23250982530859b6693eea83b8f5dd088d121`.

The complete runtime is 13,104,918 bytes, SHA-256
`b52c71bf16f637d6d6f61227baa7b12ec5cb9d8ca703c97db3428519d91862ae`.
The manifest is 7,983 bytes, SHA-256
`764daff596c99c92bc15bdb0808bc284073cc2c82c119545337a799a6901db48`.
The complete cold image is 15,028,224 bytes, SHA-256
`d296a83d02a74b4d2bee424e1e274b7dfab0c48f54853763116e6ca56692b9e0`.

## Source reproduction

```text
python3 -I -S -B apply.py --basis /absolute/complete-v22-source --output /absolute/fresh-v23-source
python3 -I -S -B apply.py --basis /absolute/fresh-v23-source --output /absolute/restored-v22-source --reverse
```

Source reversibility and cold build success are separate from semantic
qualification. Original tracked-view observations, cumulative numerical
compatibility, lifetime checks, complete native replay, and the public
entry retain their own qualification records.
