# Exact current800 to fixed858 source succession

This package proves a closed, byte-exact source transition. It does not activate
fixed858, grant runtime qualification, or close a PyTorch compatibility contract.

| Identity | Original current800 | Fixed858 candidate |
| --- | --- | --- |
| Whole HIA source SHA256 | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` | `6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd` |
| Expected native SHA256 | `083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5` | `efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4` |
| Functions / source units | 800 / 15 | 858 / 16 |
| Blocks / instructions | 10,318 / 38,309 | 10,891 / 41,140 |
| Profile witness | `current800_public_f64_view` | `native-build2` |
| Complete manifest SHA256 | `a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85` | `fff9573f04f3ce938b3ca9c658f9977a7343d7831c4568fefbd5d7fd2be02db3` |

## What is proved

All 800 predecessor functions remain present. Of those, **786 function bodies
are byte-identical and 14 bodies change**. The candidate adds **58 explicitly
named and individually pinned functions**, with none removed. The complete
orders of both source files are frozen in `contract.json`.

The 14 modified bodies are:

`entry`, `command`, `scalar_binary`, `binary`, `unary`, `conv2d`,
`pool2d`, `partial_apply_node`, `gradient_direct`, `record_body`,
`incoming_merge_edge`, `to_original_incoming_describe`,
`f64_previous_to_command`, and `predicate_command`.

The source order also changes for three retained definitions:
`predicate_command`, `pool_point_forward`, and `pool_no_grad_forward`.
The contract records every order delta; this proof does not claim that every
retained definition remained at the same byte offset.

`parent-changed.hepta` contains only the fourteen frozen predecessor bodies.
The verifier reconstructs the entire original source from those witnesses plus
the other **786 bodies read from the supplied candidate**, puts them in the
original exact order, and verifies the full original source hash and bytes.
Its forward round trip restores all 14 actual candidate bodies and all 58
declared additions in the full candidate order and must recover every supplied
candidate byte. The unchanged header is checked too. No complete predecessor
source is substituted for the inverse result.

Both complete manifests are pinned and compared field by field. Their schema
and field sets are unchanged; `name`, `runtime`, `units` and
`expected_native_sha256` change explicitly. The runtime path remains
`runtime.hepta`; its hash, byte count and structural counts change. The
thirteen `runtime800_*` application units become fourteen
`expandedincoming_*` units. The `rng03` and `owners` source and expected
object pins remain identical. The original, pinned `partition.py` regenerates
every source unit and the original `build.py::check_sources` independently
checks each complete profile. No compiler, native executable or Torch process
is started by the verifier.

The candidate manifest witness is the independently reproduced second cold
build profile, named `native-build2`. Choosing a different manifest name or
unit prefix for a later public profile requires an explicit new profile
contract and actual new profile verification. The source hash alone does not
authorize a silent manifest substitution.

## Reproduce the source proof

For a checkout whose canonical profile is still the exact current800 parent,
a complete fixed source and its first actual build can be prepared with
`unified_autograd/prepare.py --profile fixed`. Recreate the exact candidate
profile witness in a new output directory:

```sh
python3 -I -S -B tools/current_runtime/partition.py \
  --runtime "$prepared/candidate/aggregate.hepta" \
  --name native-build2 --prefix expandedincoming \
  --expected-build "$prepared/candidate/native/build.json" \
  --output "$proof/fixed858-profile"

python3 -I -S -B tools/current_runtime/unified_autograd/promotion800/source_successor.py \
  --parent-source tools/current_runtime/source/runtime.hepta \
  --candidate-source "$proof/fixed858-profile/runtime.hepta" \
  --parent-profile-root tools/current_runtime/source \
  --candidate-profile-root "$proof/fixed858-profile" \
  --restored-source "$proof/restored800.hepta" \
  --output "$proof/source-successor-report.json"

python3 -I -S -B tools/current_runtime/unified_autograd/promotion800/test_source_successor.py \
  --parent-source tools/current_runtime/source/runtime.hepta \
  --candidate-source "$proof/fixed858-profile/runtime.hepta" \
  --parent-profile-root tools/current_runtime/source \
  --candidate-profile-root "$proof/fixed858-profile" \
  --output "$proof/source-admission-controls.json"
```

The source verifier writes `PASS_SOURCE_SUCCESSION_ONLY`. Thirteen adversarial
controls must reject changed parent bytes; the real uncorrected and
forward-only predecessor sources; missing/duplicate/altered/reordered
definitions; modified witnesses/contracts; wrong image/object pins; and a
changed source unit. The controls deliberately use a poisoned byte provider
that ignores the requested digest, so the verifier must check the returned
bytes itself. Both commands enforce enabled predicates and prohibit child
processes and Torch imports.

Fresh ROG executions of both commands completed with exit 0 and empty stderr.
The retained receipt distinguishes source-only execution from native or Oracle
qualification. None of the lost pre-restart runtime evidence is used here.

## Required next gates

`GATES.md` and `gate-map.json` name the admission points for every original
mandatory runner and reader: **35 suites, 16,365 original cases**, plus the
separate full F64-view qualification. They retain the original numerical
assertions, fixture bytes, denominators and physical owner rules.

A source inverse is necessary for a reviewable successor but does not establish
that changed functions implement the same old behavior. Every original suite
must execute on the actual fixed858 image, with any newly successful original
refusal handled by an explicit recipe-specific successor and actual evidence.
The later native runtime may be selected as the default only after those gates
pass on its exact manifest, source, objects and ELF.
