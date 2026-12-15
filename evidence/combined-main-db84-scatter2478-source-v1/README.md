# Explicit main + Saved + public scatter integration

## Result and present status

This package contains two independent source candidates. The first combines fixed main commit `689bc38ec08b911f6a2d8569a60ce26cd173d7ca` with the exact completed root combined2393 source. It contains 2,474 functions. The second adds the exact production strided-layout/Version patch published at fixed main commit `db84d06c698634ee7a1939068582ecfb0fe1d2b5` and contains 2,478 functions.

The second source is the proposed next candidate. Its complete HIA body is 7,721,514 bytes, SHA-256 `c60f587d470c4a6396289c2a7fabbd6b163eb73e012f14ded1ca98a47a1a8989`, Git blob `e1fec208d906e4c3968fff8b32fb28dbc1eefdff`. The original Python parser and partitioner actually completed with 2,478 functions, 25,969 blocks, 107,422 instructions, and 44 compilation units.

Only source generation, complete source inverses, static source checks, and the original parser/partitioner have executed here. Both candidates retain null cold-build, ELF, native, pure, official, and original35 qualification fields. No existing image's results transfer to these candidates. No branch/ref, shared source, completed product execution, or UNKNOWN session was changed.

## Exact parents

| Role | Bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| Common main2313 ancestor | 7,203,447 | 42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450 | 49030de85dd3831220a6e6bb1dd408f78176fc95 |
| Main2394 reconstructed from fixed689bc | 7,477,254 | 896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3 | dc6a12137cbe2d94b923fd9b7c8fa3547421c677 |
| Root combined2393 | 7,436,812 | 08133c683273462ef095fa0bbdb82dbd076fa7a50527ba4eb4a9b2dae41dd892 | bc4be021d402e40c36e74bd778346fd2c09c0ec4 |
| Main2398 reconstructed with exact db84 patch | 7,488,149 | 99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d | 0610c8529ad6f9da8c17c501c4d198b64354ecd3 |

The full current main source was reconstructed through its original, pinned composers: 2305 → 2322 → 2330 → 2350 → 2394. The complete 2313 source was independently reproduced from the restored2305 parent. The db84 patch was then run through its original composer, producing2398. All generated complete bodies and original source reports are retained. An initial missing-helper preparation failure is preserved separately; no product was executed in that attempt.

The comparison is frozen at these commits. Later main changes are outside this source package.

## Minimal integration and actual conflicts

Relative to common2313, main2394 adds81 function names and changes10 existing functions. Root2393 adds80 function names and changes4. The new-name sets have no overlap. The only existing function changed by both sides is `command`.

Main's complete changed set is:

- `command`
- `partial_check_node`
- `gradient_direct`
- `private_tensor`
- `expm1_previous_incoming_describe`
- `scalar_previous_incoming_mark_preserve_targets`
- `partial_apply_node`
- `rankn_descriptor_valid`
- `rankn_adview_common_private_base`
- `rankn_triidx60012_previous_command`

Root's set is `command`, `saved_release`, `so_audit_records`, and `optimizer_audit`. Every common function retains the same parameter types/order, results and effect declaration.

The first composer uses main2394's complete source order, replaces those four root functions with their exact root bodies, and appends the root80 additions. Only `saved_adleaf60001_previous_command` is rebased: its body is the complete current main command, with the function declaration name changed once. No command condition or fallback body is reconstructed from snippets. This preserves2,390 main bodies and79 root added bodies byte-for-byte. The complete inverses recover both parents, including all nonfunction bytes.

The db84 successor changes exactly two of those2,474 bodies: `strided60015_contribution` and `strided60015_backward`. It adds four exact main bodies, including complete old contribution/backward aliases. The other2,472 bodies remain unchanged. Its complete inverses recover the prior2474, current main2398, original main2394, and entire root2393.

The machine reports contain every function's three-part identity, ABI, full direct call graph, all original replacement bodies, addition order, and thirteen complete router traces. All external dependencies are unchanged.

## Actual public functionality brought together

| Command | Existing implementation retained |
| --- | --- |
| 60001 | F32 rank0–4 Saved original AD-leaf identity and retention |
| 60002 | Six-dtype noAD narrow-copy |
| 60003 | Select backward with corrected functional output Version |
| 60004 | Slice backward with corrected functional output Version |
| 60005 | Diagonal backward |
| 60006 | Six-dtype select-scatter; canonical/full-storage base; exact source shape |
| 60007 | F32-only slice-scatter with its two independent F32 admission checks |
| 60010 | Triangular forward |
| 60011 | Triangular autograd |
| 60012 | Triangular integer indices |
| 60013 | Overlap-aware triangular writes |
| 60014 | True noAD strided-view construction |
| 60015 | F32 rank5–64 direct-contiguous-leaf strided autograd |

The router proof evaluates only the fixed const/getr/branch dispatch spine as source; it does not execute tensor instructions. It confirms each exact command target and complete fallback chain. This is stronger than merely observing that the numbers are present in text, but it is not runtime numerical qualification.

The 60006 and60007 bodies are byte-identical to root2393. The shared base admission's six-dtype range does not expand60007: its two F32 guards still precede that admission. Empty, scalar, zero-stride source, source/base shared-storage, exact-shape and no-broadcast boundaries remain the original implementation's boundaries.

## Why the db84 patch is explicit

The old2394 source restricted backward to a creation-time Version equal to the current shared Version. Pure as-strided backward uses saved geometry rather than tensor values. The db84 patch removes only that equality precondition; the existing rank, finite-seed, shape, retain and geometry checks remain. Creation-time metadata and the shared Version counter still exist. The Saved60001 stale-Version checks are untouched.

For the first leaf gradient, the patch checks the native layout contract, returns the original contribution when it already obeys the contract, and otherwise creates a compact gradient with the leaf's strides and exact logical F32 bytes. It clears the obsolete temporary's public marker only after the copy and new gradient Version transition succeed. Existing-gradient accumulation is unchanged. This aligns the source intent with the locked upstream `grad_layout_contract.h` and `accumulate_grad.h`; the exact source files were retrieved and retained.

These are production HIA changes, not an expected-value adjustment. Their native/official behavior on the new candidate remains unmeasured here. The separately defined112 singleton-layout and60 shared-Version cases must execute on the new image together with the original2088 direct-leaf cases. Empty leaves and unusual singleton strides are retained in that112 population rather than assumed correct from a nonempty example.

## Owner and lifetime compatibility

The absence of function-name conflicts is not sufficient proof of shared-state behavior.

The Saved60001 root accepts F32 requires-grad leaf roots at rank≤4. Its private retention increments the existing312 private and208 total references; its own Saved records are distinguished in the kind5 table. Its336 scratch audit only covers its own exact Hold identities. Its release and legacy fallback paths remain whole original bodies. All these functions are unchanged again by the db84 successor.

Main60015's new AD descriptors require F32 rank>4. Its admitted direct leaf is contiguous, has at most256 elements, and a view has at most4096 elements. This domain is disjoint from60001 on the same tensor. The main source adds high-rank descriptor/private handling only after the complete existing handler rejects that node. It uses the existing gradient binding fields rather than resizing the state or Owner tables.

Those facts make the source merge narrow. They do not establish every mixed lifetime: a new ordinary public test must keep low-rank Saved roots and high-rank graph leaves alive within one Owner, exercise both release orders, preserve exact Storage/Version relations, and test Saved stale unpack alongside geometry-only backward after an ordinary alias value mutation. No private descriptor corruption or internal state injection is part of this plan.

The existing family/220/221/kind3 and captured training routes also remain reachable. Their numerical, state, captured-empty-key and rollback predicates need same-image execution. Existing results from isolated2136, main2322/2350/2394, and root2393 are retained separately.

## Concrete next execution

The original parser produced44 units:42 core and two support units. The next own build therefore requires44 fresh objects and one linker process, not the parent's43-object profile. Under the root evidence convention this yields138 immutable product bodies (44 source/object/stderr triples plus six final/tool products), with build and manifest metadata separately bound.

Use the exact pinned compiler and image16 linker, a32MiB link input limit, the original16-parameter/3-result backend limits,64-object bound, original stack bound and existing resource controls. Build two fresh outputs from the new source and compare all product bytes and complete inputs. The resulting ELF is currently null. Main's older product-count convention includes different metadata; it must not be copied as an unexplained numeric count.

The separate `execution-plan.json` lists all original suites to rebind, their finite populations, and the required mixed public lifetimes. The minimal useful order is:

1. Independent new source/cold binding and all44-unit products.
2. The original Saved20,60006/356 and60007/102 lifetimes plus their unchanged pure and strict reference comparisons.
3. Original corrected select/slice/diagonal and narrow populations.
4. Main direct-leaf2088, the separate112 layout and60 Version cases, and bounded public allocation/recovery.
5. Main triangular forward/indices/AD/writes, true strided views and training/captured/family suites.
6. All original35 groups and the separate original F64-view group before default promotion.

This is an execution plan, not a claim that any numbered step has run on2478.

## What still blocks the default800 switch

The current Makefile's ordinary build/test path still selects `tools/current_runtime/source/manifest.json`, named `current800_public_f64_view`, with800 functions,15 units and its old expected ELF. It then invokes the original F64-view and current-runtime qualifiers. New candidates are separate opt-in build entries.

There are concrete code and qualification dependencies:

- The default builder and qualifier pin the older761a941f linker/profile. A new explicit image16/44-unit admission must replace this selected profile through a complete derivation.
- `tests/current_runtime_admission.py` contains exact800/15 checks and historical fusion/cat whole-source inverse obligations. Changing two counts does not satisfy that admission.
- `tests/qualify_current_runtime.py` runs35 original groups totalling16,365 cases. The separate F64 view group has1,124 cases/1,175 sessions. Generator131 also compiles/relinks real objects for ABI tests. None of these whole-suite qualifications exists for2478.
- Current35 is one35-case group, not the entire35-group corpus. The existing283 absolute optimizer-Version differences and graph-retention observation remain separately open.
- `tools/acceptance_contracts.py` has an empty verifier registry for the full2,590 native/688 derivative/17 subsystem contracts. Passing finite regressions is not completion of those domains.

The original AsStrided16 and newly recorded Metadata10 concern the2350 image, not2394,2398 or2478. AsStrided16 retained16 cases,10,272 assertions,21,892 exact words and original Owner checks; its successful result is useful as an unchanged gate to rerun, not a result to relabel.

## Source reproduction

After materializing the complete package map, run the second composer with explicit inputs:

```sh
python3 -I -S -B compose.py \
  --prior inputs/prior2474.hepta \
  --main-before inputs/main2394.hepta \
  --main-after inputs/main2398.hepta \
  --extension inputs/root2393.hepta \
  --base-composer compose2474.py \
  --prior-inverse inputs/prior2474-inverse.json \
  --helper source_helper.py \
  --output /absolute/fresh-source-output
```

The original source checker, first composer, original main reconstruction scripts/inputs, exact db84 composer and all parent bodies are included by complete actual Git identities in the manifest. Original parser outputs, streams, preparation failure, all generated source and full inverses are retained. Restored copies must receive new physical identities; an archive restore must not claim old inode identity.
