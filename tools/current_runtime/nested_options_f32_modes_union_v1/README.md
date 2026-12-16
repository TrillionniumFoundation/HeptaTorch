# Complete 2483 F32 mode and wire source union

The compose.py constructor reconstructs the complete 2469 native source from
the fixed actual 2440 source, reconstructs the complete explicit factory-mode
and opcode 60012 2454 source, and combines their disjoint changes. It produces
source and a full source proof. The separate build.py route compiles the complete
combined source twice with the fixed native tools and records both cold builds.
Numerical qualification requires separate execution on that resulting image.

## Inputs and exact output

| Input or output | Functions | Bytes | SHA-256 |
|---|---:|---:|---|
| Fixed actual common source | 2440 | 7567571 | c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e |
| Reconstructed receiving source | 2469 | 7642280 | c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817 |
| Reconstructed F32 mode/wire donor | 2454 | 7659142 | 34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314 |
| Complete combined candidate | 2483 | 7733851 | d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0 |

The receiving branch changes eleven existing functions and adds twenty-nine.
The donor changes only command and backward_command and adds fourteen.
The changed-name and added-name intersections are both empty. The candidate
preserves all 2467 other receiving bodies, including the full mapped IEEE pass,
typed direct-layout handling, comparison functions, and corrected Int32 bitwise
functions.

The constructor applies the original strict direct-layout, comparison, bitwise,
mapped-IEEE, and CFG patch APIs. It preserves their complete source controls and
proofs. The CFG patch is called only on its original explicit 2461, 2462, and
2468 domains; its count guard is unchanged. The complete original 2454
constructor is also rerun. Whole-source inverses restore both complete input
parents and the common source, including function order and every source byte.

The fixed actual 2440 aggregate is the reconstruction anchor. Historical outer
cold-build receipts are not rerun or reclassified by this source constructor.
The proof explicitly reports old_outer_cold_admission_reexecuted=false.

## API and CLI

The module exports:

- compose(parent_raw, donor_raw, common_raw, rng_raw, owners_raw), returning
  (candidate_bytes, complete_proof).
- check_sources(), which executes the original fixed source controls without
  constructing or qualifying a native image.
- ARGUMENTS = ("parent", "donor", "common", "rng", "owners").
- PREFIX = "hianestedf32modesunion".
- PROFILE = "nestedf32modesunion_2483".

Use the pinned isolated CPython 3.12 interpreter:

    python3.12 -I -S -B tools/current_runtime/nested_options_f32_modes_union_v1/compose.py \
      --parent reports/nested_options_f32_modes_union_v1/original2469.hepta \
      --donor reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta \
      --common reports/f32_factory_explicit_modes_v1/original2440.hepta \
      --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
      --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
      --output FRESH_OUTPUT

The fresh directory receives aggregate.hepta and source-admission.json.
The report schema is heptatorch.nested-options-f32-modes-union.source.v1, with
status PASS_COMPLETE2483_F32_MODE_UNION_SOURCE_AND_INVERSES. It contains the
complete constructor identity, input_paths, input_identities, all fixed and
transitively captured source inputs, all original native branch admissions,
all three full source inverses, complete linked dependency graph, and full
deterministic partition identities.

Every source read is complete and checked again. The source ledger pins both
bytes and SHA-256 for all thirty-two explicit inputs; the unchanged original
patches capture and validate their additional complete source dependencies.

## Current dependency boundaries

The old donor wire closure has 685 functions. The combined closure has 694.
Four complete transitive bodies are deliberately the newer receiving versions:

- tb220_private_gradient
- tt60011_direct_leaf
- tt60011_legacy_leaf
- u1542_rankn_adview_or_original_descriptor_valid

Their complete original direct-layout inverses and unchanged argument/result/
effect signatures are required. Ten newer dependencies become reachable and
the old tb221_source_leaf dependency is no longer reachable from this wire
entry. The proof records all names and full body identities. It does not claim
that the donor's entire old transitive closure is byte-identical.

The full receiving closures rooted at tdl60011_prepare_direct,
tdl60011_layout_accumulation_pass, tt60011_backward,
rankn_i64_compare_command, and rankn_i64_bitwise_command remain byte-identical,
with the same reachable sets. All ten Owner support bodies, nineteen aggregate
Owner import bodies and ABIs, and the complete RNG support source remain
unchanged.

The inherited whole-source SSA/call auditor and CFG reader cover every current
function, including the existing entry function's no-result instructions. The
original F32 local type checker separately validates the sixteen changed or
added mode/wire bodies. No frozen parser is loosened or replaced.

## Deterministic partition

The unchanged pinned partition_portable.py produces forty-two core units plus
the complete original RNG and Owner units: forty-four total units.

| Maximum or census | Exact value |
|---|---:|
| Aggregate functions | 2483 |
| Aggregate blocks | 26133 |
| Aggregate assigned instructions | 106733 |
| Unit source bytes | 281327 |
| Definitions in one unit | 65 |
| Declared functions, including imports | 217 |
| Imports in one unit | 152 |
| Blocks in one unit | 995 |
| Instructions in one unit | 3599 |

The ledger contains all forty-four complete unit byte lengths and SHA-256
identities. The executable constructor reruns the original planner and its
complete unit parser, then compares every result. A count of sixty-five
definitions must not be substituted for the native declared-function bound;
imports are included in the latter.

## Two complete cold builds

The workflow .github/workflows/hia-nested-options-f32-modes-union.yml runs the
complete old source controls, verifies both new whole-file source inverses,
reproduces the fixed compiler and image16 linker, then invokes:

    python3.12 -I -S -B tools/current_runtime/nested_options_f32_modes_union_v1/build.py \
      --parent reports/nested_options_f32_modes_union_v1/original2469.hepta \
      --donor reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta \
      --common reports/f32_factory_explicit_modes_v1/original2440.hepta \
      --compiler PATH_TO_FIXED_COMPILER \
      --linker PATH_TO_FIXED_IMAGE16_LINKER \
      --output FRESH_NATIVE_OUTPUT

The builder binds forty-two fixed source inputs and every additional complete
input in the current constructor proof. It stores their complete immutable
snapshots. The standalone partition must reproduce every one of the forty-four
unit byte strings. Each cold build independently compiles all forty-four units
and links a fresh image. Both sets of complete objects, both images, all stack
records and all original process/resource predicates must agree.

The host source composition stage has a 7,200-second ceiling; standalone
partition remains 600 seconds and each complete cold build remains 7,200 seconds.
The original per-compiler/per-link limits are retained by the unchanged portable
build layer. The workflow archives and rereads the whole resulting directory.

A successful builder emits
PASS_COMPLETE2483_F32_MODE_UNION_TWO_COLD_BUILDS_ONLY in candidate.json.
This status covers construction and compilation. Actual application execution
and all current same-image numerical gates remain separate requirements.
The new workflow is awaiting its first actual Actions result.

## Qualification scope

The saved host reconstruction was performed in JavaScript over complete fixed
source texts. The author also checked the full current control-flow census,
the original whole-function SSA/call predicates, and the sixteen F32 typed
bodies in that host environment. Python source execution, HIA compilation,
native execution, and Torch numerical qualification have not been performed
by this package author.

A fresh combined image still requires both complete cold builds and the
original same-image numerical populations. These include typed 3104 and
mapped direct 104, full comparison and bitwise families, full binary and
reduction populations, forward 4944 plus resource 12, AD 906 plus resource 12,
retained-view lifetimes, full F32 5436 and 720 lifecycle and physical replay,
and all four explicit factory-mode pairs using real opcode 60012 requests,
responses, and late rollback. Existing mathematical predicates, per-request
native deadlines, resource limits, and historical FAIL records are unchanged.
Public qualification remains HOLD.
