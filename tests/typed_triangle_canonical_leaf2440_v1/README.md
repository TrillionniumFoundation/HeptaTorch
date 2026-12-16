# Complete typed3104 regression on the canonical leaf2440 image

This package receives the entire original typed3104 numerical, physical, refusal and resource suite on a fresh canonical leaf2440 image. Its workflow is `.github/workflows/hia-typed-triangle-canonical-leaf2440.yml`. The only native change is the frozen correction to `u1524_rankn_leaf_enable`: successful requires-grad returns the validated canonical Tensor handle, including for a same-frame reference input.

The selected parent remains the complete 2,440-function source. The 2,483-function union deliberately extends the noncontiguous direct VJP domain; this regression retains the original four unsupported-domain cases and their exact refusals. These files are source-only until the new workflow actually completes. No previous diagnostic, source proof, cold build or image result supplies numerical qualification. Public qualification remains **HOLD**.

## Complete source and receiving derivation

The complete original source is `reports/f32_factory_explicit_modes_v1/original2440.hepta`: 7,567,571 bytes, SHA-256 `c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e`. The canonical source is `reports/public_leaf_canonical_handle_v1/candidate2440.hepta`: 7,567,779 bytes, SHA-256 `56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e`.

The published constructor reconstructs the entire candidate from the entire parent. All 2,439 other complete function bodies and their order remain unchanged. The complete 28-node dependency set is unchanged; its 27 non-target bodies and the separately protected 32 support bodies remain byte-identical. Original validation, requires-grad write, failure paths, public protocol, external ABI, transactions and Owner layout are unchanged. The source ledger records three local edits and whole forward, position-based inverse and global inverse.

The frozen Python parent is `tests/typed_triangle_initial_page_v1` at `6ab21f1f335e43ba27e36dd1dc3d230d1fc77d45`. The entire original `source.check` reruns, including all original source, Payload, CodeType, page-reader and receipt-directory controls. The new `source.py` additionally checks the receiving derivations, current modules, source constructor, complete cold-builder derivation, expanded producer inventory and entire new workflow.

`receiving-edits.json` contains complete original texts, literal edits, intermediate identities and all three whole-file replays. The copied `native-source-edits.json` remains byte-identical historical input and is never used as the new receiving derivation. `workflow-edits.json` independently restores the entire original 230,247-byte workflow.

All complete original program/native/replay/negative/resource function bodies remain unchanged; their physical import hashes receive the new admission transitively. Base observer, observer and predicates are whole byte-identical copies. Only receiving admission functions and launcher/final-reader metadata change. All nineteen actual CodeType fields, nested constants and source locations remain checked.

The original six-control actual-code function names its binder entry `admit_application`; the paired binder exposes `admit`. An explicit four-occurrence literal derivation retains the complete control body with all three inverses. All five original numerical/physical code mutations and the actual paired-admission mutation must still reject.

## Four fresh cold images

After the original fixed compiler/input32/image16 bootstrap, the workflow calls the unchanged published `tools/current_runtime/public_leaf_canonical_handle_v1/build.py` once with `--profile 2440 --side parent` and once with `--profile 2440 --side candidate`. Both take:

```sh
--parent reports/f32_factory_explicit_modes_v1/original2440.hepta
--compiler "$root/toolchain/hepta-stack-budget/native/stack-module-compiler"
--linker "$root/linker16/generator-session-linker-image16"
```

Their outputs are `$root/parent` and `$root/candidate`, where `root="$RUNNER_TEMP/hia-typed-triangle-canonical-leaf2440"`. Each contains `cold-a` and `cold-b`, all 44 object units and each whole linked ELF. Admission requires all 176 objects and 180 compile/link children across the four builds, retaining every original source/manifest/process/inode/mode/input-snapshot/stack/tool/limit predicate.

The complete published paired reader `tests/public_leaf_canonical_handle_v1/admission.py::admit(parent, candidate)` also requires identical bytes for 43 unaffected object units and the declared changed unit 19. This receiver does not depend on the separate paired160 numerical result.

The new `native_admission.bind(binary, candidate_json)` requires exactly `candidate/cold-a/heptatorch`, `candidate/candidate.json` and the sibling complete `parent` build. Every native and pure report embeds this same complete four-cold/source proof, rebound before and after execution. Parent/candidate build provenance and actual runtime results remain distinct.

## Unchanged numerical and physical obligations

| Population | Required count |
|---|---:|
| Fresh actual public Half/BFloat16 graphs | 3,104 |
| Main native sessions | 194 |
| Committed backwards | 24,832 |
| New typed backwards / original221 backwards | 18,624 / 6,208 |
| Complete lifetime phases | 49,664 |
| Published gradients | 6,208 |
| Actual Owner-byte corruption controls | 102 |
| Unsupported direct sessions / atomic refusals | 4 / 24 |
| Original resource sessions | 12 |
| Late allocation failures / same-process backward recoveries | 96 / 96 |

The original setup still requires creation and requires-grad to return the same nonzero root token, with all original empty-payload conditions. No fixture, expected equality, status or raw response is changed or projected. Complete original frame/Owner/CAS readers retain all 84 descriptor words, eight tables, Version/lifetime/alias checks, EOFs and process receipts.

Negative sessions retain 12 late rollbacks and eight stale-permission refusals. Resource sessions retain 20 MiB / 128 MiB limits, the full original failure operand and 192 complete physical lifetime phases. Literal actual reference values, layouts, strides and singleton-stride observations remain unchanged.

| Supervised stage | Original deadline |
|---|---:|
| native | 7,200 seconds |
| replay | 7,200 seconds |
| negative-native | 600 seconds |
| negative-replay | 600 seconds |
| resources-native | 1,800 seconds |
| resources-replay | 1,800 seconds |

The one-job workflow retains its 360-minute limit. Twelve entire original source/bootstrap/private/reference/custody steps differ only in their temporary root. The original fresh reference collector retains its actual 7,200-second host budget. Native supervisors, request deadlines, cleanup bounds and resource limits are unchanged.

## Fresh reference, execution and final reader

The entire original private preparation installs the locked official wheel/dependencies, retains full resolution/install reports, copies and verifies the private interpreter and support files, and checks original wheel members and mapped libraries. The unchanged collector observes all 3,104 public graphs. Original complete environment/dependency checks rerun afterward, followed by full reference custody and actual 7,200-second receipt readback.

After source admission and four cold builds:

```sh
python3.12 -I -S -B tests/typed_triangle_canonical_leaf2440_v1/launch.py \
  --binary "$root/candidate/cold-a/heptatorch" \
  --candidate "$root/candidate/candidate.json" \
  --reference "$root/evidence/typed-reference/observed" \
  --output "$root/evidence/typed-native"

python3.12 -I -S -B tests/typed_triangle_canonical_leaf2440_v1/qualify.py \
  --binary "$root/candidate/cold-a/heptatorch" \
  --candidate "$root/candidate/candidate.json" \
  --reference "$root/evidence/typed-reference/observed" \
  --suite "$root/evidence/typed-native" \
  --reference-custody "$root/evidence/typed-reference-custody.json" \
  --reference-budget "$root/evidence/typed-reference-budget.json" \
  --output "$root/evidence/typed-native-qualification.json"
```

Final schema: `heptatorch.typed3104.canonical-leaf2440.complete-native-qualification.v1`. Only after all actual gates succeed may status become `PASS_COMPLETE_CANONICAL_LEAF2440_TYPED_TRIANGLE3104_NATIVE_PHYSICAL_AND_RESOURCE_SCOPE`. The report retains every original count, complete actual reference provenance, all six full process receipts, complete native/auxiliary inventories and both historical/current source proofs. It explicitly records `native_HIA_changed=true`, `old_image_qualification_transferred=false`, `whole_pytorch_contract_qualified=false` and `public_qualification="HOLD"`.

The artifact retains both complete build directories, all four ELF copies, compiler/linkers, input/source snapshots, installed/private reference environments, raw numerical/Owner evidence and complete original/receiving workspace sources. The unchanged archive writer and complete sequential reader verify every payload and mode, and compare all four selected native images plus compiler/linker to actual original bytes. Partial failure evidence is also retained and uploaded.

## Historical failure remains separate

Original run `49804650246` remains failed. Published saved-data diagnostic `49854344872` observed create return `0x101000001` and requires-grad return `0xFE000001` (reference1) in the first failing case. Original nonzero/empty-payload conditions held; equality failed. There were zero completed native cases/sessions and no Owner witness after that failing frame. This receiver neither infers the unobserved post-state nor reclassifies the old run.

The native correction addresses the complete source return contract. Its actual result still requires the new native run and full pure replay. Earlier page-reader and receipt-directory failures also retain their original conclusions. This scoped route does not qualify the 2,483-function union, other binary/reduction/F32 populations, unsupported direct VJPs, general dtype promotion or the full PyTorch rewrite.
