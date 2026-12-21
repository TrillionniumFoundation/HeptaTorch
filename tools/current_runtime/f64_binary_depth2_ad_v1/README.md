# Bounded F64 binary depth-two autograd

This increment makes the ordinary F64 graph `(x * w1) * w2`, followed by `sum()` and `backward()`, work with the existing public Tensor and ModuleList APIs. The earlier image refused the second multiplication with native status 5. No Python production file changes in this namespace.

The new source adds a finite second binary layer with complete parent VJPs, Saved checks, retained gradients, and release handling. It preserves the independently implemented complex same-dtype view increment. A third binary layer remains explicitly refused. General F64 DAG traversal is still open; this package does not claim to implement it.

## Public verification

From a repository checkout, run:

```sh
python3 -I -S -B tools/current_runtime/f64_binary_depth2_ad_v1/run.py --output /tmp/heptatorch-f64-depth2-review
```

Use a new output directory. This command restores every archived byte with its original mode, records new physical identities, rematerializes the complete source, checks all 31 units and original compiler limits, rereads all 66 cold-build products, recomputes object/stack resource bounds, and replays the complete recorded requests and responses. It also reruns the fixed-reference comparers. It does **not** start the native image, the compiler, or Torch.

The original source, actual ELF, compiler, linker, all cold-build objects, complete process streams, fixtures, reference observations, and failed runs are included. The compressed archive contains 2,919 logical files / 231,977,115 bytes, represented by 1,628 distinct complete byte strings. Deduplication does not create hard links when restoring; every restored file receives an independent physical identity. Allow about 300 MB for restored originals and rematerialized source.

`restore.py --output NEW` is also available alone. `--compare-originals` additionally reads the recorded original absolute paths and compares every byte, mode, and original physical identity; that option is only useful on the producer's still-intact workspace. Ordinary public use has no dependency on those absolute locations.

## Source and producer identity

| Item | Bytes | SHA256 |
|---|---:|---|
| Merged runtime | 12,114,923 | `60f747ef99b4a689ec8cd7fc7ecb5a730e479a0979c3807d12758e312a605c60` |
| Manifest | 6,065 | `671586adac6eebd374a2b9fab9a5e6ed4217565539b7152ab3b532e7bf77c936` |
| Native ELF | 14,041,088 | `a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2` |
| Actual build receipt | 49,256 | `0a058043655532932896f33316f5a9f76921370ae62b169b780736de64f84460` |

The direct source basis is `d979cf65…` / image `879d5643…`, which contains the complex same-dtype view change. Its whole runtime is independently inverted to the preceding `8d3e40cb…` source. This increment modifies only three old bodies and adds five helpers, without moving old functions. All 3,778 other old bodies and 29 complete units remain byte-identical to d979; the matching 29 complete object files also remain identical.

Modified bodies:

- `f64binary_broadcast_forward_v1`
- `f64binaryad_node_valid`
- `f64binaryad_backward`

Added helpers:

- `f64binary_depth1_valid_v1`: the old complete validator under a distinct name.
- `f64binary_depth2_operand_v1`: selects the existing operand domain or an original depth-one binary node.
- `f64binary_depth1_backward_v1`: the old complete binary backward path, with its original validator bound explicitly.
- `f64binary_depth2_saved_check_v1`: checks the outer node and selected inner binary Saved state before gradient changes.
- `f64binary_depth2_parent_backward_v1`: sends contributions through the old depth-one backward path or existing leaf/view accumulation.

The full before/after/added bodies, exact textual derivations, old unit headers, manifest, and whole inverses are loose reviewable files under `delta/`, `helpers/`, and `fusion/`. `source/materialize_v3.py` is the actual successful producer, unchanged. Its two earlier source-checker failures are archived as real failed runs: one omitted support-module targets from the static call graph; the second conflated private names from different modules. The final checker resolves calls by original unit/import scope. No failed native build was concealed by those corrections.

## Actual numerical and API results

The new image completed **200 native sessions / 7,688 frames**. The public entry keeps these populations separate:

| Population | Cases / sessions | Frames | Reference and result |
|---|---:|---:|---|
| Ordinary F64 two-layer matrix | 44 | 2,918 | 44/44; independent exact Fraction model plus explicit native boundary controls |
| ModuleList tensor cases | 6 | 372 | 6/6 match the fixed Torch56 observation; the other 50 Torch56 cases are pure API observations and also match |
| Original complex neg44 integration | 44 + 12 controls + 2 real AD = 58 | 1,648 | 44 fixed Torch cases, all controls, 1,752 comparison fields and 2,396 exact negative components |
| Expanded complex neg64 integration | 64 + 12 controls + 2 real AD = 78 | 2,240 | 64 fixed Torch cases, all controls, 2,532 comparison fields and 6,376 exact negative components |
| Complex view lifecycle | 14 | 510 | 14/14 and 716 assertions |

The ordinary matrix covers all 16 ordered pairs of add/sub/mul/div, right-nested noncommutative operations, repeated parents, branches sharing a leaf, broadcast reductions, transposed input, empty/scalar/rank-four shapes, constants, sum/mean, retained repeated backward, release orders, and selected refusal/recovery behavior. It uses `1e-13` absolute and relative tolerance for its finite Fraction-derived values. It does not turn that finite tolerance into an all-IEEE claim.

For the motivating F64 graph with `x=[4,5]`, `w1=[2,3]`, and `w2=[1.5,-2]`, the actual result is `y=[12,-30]`, loss `-18`, and gradients `x=[3,-6]`, `w1=[6,-10]`, `w2=[8,15]`. The fixed Torch comparison also verifies both ModuleList zero-gradient modes and their version observations. No Torch reference was recaptured for this increment.

The complex regression comparers retain strict NaN payload/sign, signed zero, geometry, storage/version, and complete wire checks. Their fixed Torch populations are independent of the ModuleList Torch56 observation and the Fraction matrix.

## Preserved history

| Historical population | Sessions | Frames | Original outcome kept |
|---|---:|---:|---|
| First ordinary capture | 44 | 452 | 0/44: 40 second-forward status-5 refusals and four DType observer errors |
| Corrected observer, unchanged baseline | 44 | 568 | 4/44; all 40 two-layer cases still refuse at the second forward operation |
| Original ModuleList capture | 6 | 313 | Five tensor cases returned; F64 chained multiply refused before sum/backward/zero_grad |

These **94 sessions / 1,333 frames** remain failed where originally failed. The observer correction is an explicit one-expression whole-file inverse, `int(metadata.dtype)` to `metadata.dtype.value`; no fixture or numerical expectation changed. The complete public replay therefore covers **294 sessions / 9,021 frames**, not merely the successful subset. All request bytes are reconstructed or checked by the unchanged recorded-wire readers, responses are parsed completely, and both stream ends and process terminals are checked.

## Resource constraints and restoration

All 31 units were cold-compiled with the original compiler and linker; all 32 tool processes exited zero with complete stdout and empty stderr. No object was reused. All 37 producer inputs and 57 source-materialization inputs retained their complete bytes and physical identities in the original run.

- External calls: **31,951 / 32,768**.
- Unit03: **8,180 / 8,192** instructions; only 12 remain.
- Maximum recomputed stack path: **363,328 bytes**.
- All 14 original source/object/function/block/instruction/parameter/result/link/image/stack limits remain unchanged.

The public product reader changes only explicit original-path resolution. The resource reader additionally distinguishes the archived historical physical identities from the newly restored file identities. Both adapters include their complete original source and exact whole-file inverse; no resource assertion or numerical expectation is removed. The public entry checks the inverses before invoking them.

After the public command, an optional fresh cold build can be performed from its `source-rematerialized` output using the original builder and the included toolchain. The actual original command and full stdout/stderr are restored under `originals/session/cold-control-v1`; use a fresh output and the corresponding restored source/toolchain paths. Such a new build has a new execution identity and is not implied by running the offline public entry.

## Qualification boundaries

This is a bounded F64 depth-two increment with finite ordinary and integration evidence. The original third-layer refusal remains tested. General F64 DAGs, arbitrary operation composition, all failure prefixes, all IEEE inputs, and broad PyTorch coverage remain open. The existing shape/rank/count/dtype/Saved constraints are retained. Default image selection, original35, source33, and the full-rewrite status remain unchanged and explicitly unqualified by this package.
