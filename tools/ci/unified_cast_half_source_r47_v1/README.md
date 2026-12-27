# Combined cast, half and unified-client source integration

This workflow reconstructs the frozen CDE822e source and half18 source through
their published commands, applies the fixed combined-source composer, reconstructs
the published unified clients, applies the new half-client source overlay, and then applies the fixed BF16
ToCopy no_grad fill source repair. An independent stage applies the fixed half/BFloat16
channels-last direct-cast source and frontend increment. Two final stages append the
fixed half/complex graph and frontend package, then the generic ToCopy no_grad fill
source increment. The chain executes source reconstruction and Python source validation only.

The original source helper remains fixed to publication
b9a6f718286b4325678551bcff1149ccb6f1898b. Stage 7 now invokes the explicit
capacity/support sibling entry in combined_cast_half_view_support_r47_v4.
It preserves the saved-axis V2 repair and the V3 whole-function relocation, then
resolves complete original support exports and ABI declarations. The complete
original helper and all earlier sibling files remain available to later consumers. The new client materializer is fixed to
publication 4b793dc815462478c1f22fd5e82b61195be98d39. The BF16 source repair is fixed to publication
e49e6ca00794a46b77f231a636e3b2afebbf6792. Stage 10 invokes the explicit capacity-owner
sibling in bfloat16_capacity_owner_source_r47_v2, fixed at
c981bb523b24d38b851e1d3f77d1c0adcd2ca651. It retains the original BF16 specification,
converter, graph checks and 17-instruction product increment while verifying the
whole relocated resize owner and both composition orders. The format package is fixed to
3637d2af3a758d0f9469df75a3e9aa50a8ffa955, including its final twelve-file manifest
and source snapshots. The half/complex package is fixed to
118572120c06573da1cf5ae06023ca547aa8c72b and the generic fill package to
7c8499721ab7d0423fe4ce295760b3b4e4e62fce. All seventeen complex-package files and
all sixteen generic-fill files are pinned. Their complete file identities
are in INPUTS.json. The client edit preimage remains the original unified28
endpoint; this workflow does not replace either client with a different branch.

## Invocation and complete checkout

Use the complete checked-out repository. Recursive parent packages validate their
own original manifests and source identities; a sparse checkout can omit a
required ancestor. The workflow checks out depth 1 without persistent Git
credentials. It does not fetch packages or dependencies during reconstruction.

The runner requires an actual GitHub Actions run identity, a matching checked-out
commit, systemd with passwordless sudo, and cgroup v2. It is not an offline
substitute for those execution receipts.

~~~bash
/usr/bin/python3 -I -S -B \
  /absolute/checkout/tools/ci/unified_cast_half_source_r47_v1/RUN_CI.py \
  --repository /absolute/checkout \
  --output /fresh/absolute/output
~~~

The new independent workflow is .github/workflows/combined-cast-half-source-r47.yml.
It does not rerun or cancel the previous retained-cast, half-view or ten-stage jobs.
The existing ten-stage run 52132366902 / job 161201984657 remains a distinct
execution of its original commit and controls.

## Thirteen bounded stages

Every stage executes the complete published CLI in a fresh Python process.
ORIGINAL_CGROUP_RUNNER.py and STAGE_ENTRY.py are unchanged complete copies of the
published supervisor and observer. Before executing a product command, the observer
checks its real cgroup memory.max, systemd RuntimeMaxUSec, ControlGroup, Nice,
CPUQuotaPerSecUSec, UID, GID, working directory and exact command.

| Stage | Exact product entry | Wall budget | MemoryMax | Output used by the next stage |
| --- | --- | ---: | ---: | --- |
| cde-parent | owned_none_offset_accumulator_updates_r47_v1/materialize.py | 300 s | 2 GiB | cde-parent/candidate |
| cde-recover | recover_cde822e_source_r47_v1/RECOVER_SOURCE82.py | 120 s | 1 GiB | recovered822e/candidate |
| halfview-380a | lowrank_permute_saved_metadata_r47_v1/materialize.py | 300 s | 2 GiB | parent380a/candidate |
| halfview-half15 | lowrank_half_real_cast_candidate_r47_v1/apply.py | 120 s | 1 GiB | half15/candidate/assembly |
| halfview-half17 | lowrank_half_integer_backward_r47_v1/apply.py | 300 s | 2 GiB | half17/assembly |
| halfview-half18 | lowrank_half_float8_cast_r47_v1/apply.py | 300 s | 2 GiB | half18/assembly |
| combined-source | combined_cast_half_view_support_r47_v4/COMPOSE_RESTORED_SOURCE_V4.py | 180 s | 2 GiB | combined/candidate and combined/STATIC_SOURCE_INDEX.json |
| unified-clients | unified_public_interfaces_r47_v1/materialize.py | 120 s | 1 GiB | unified-clients/client14 and unified-clients/canonical_client14 |
| unified-half-clients | unified_half_clients_r47_v1/MATERIALIZE.py | 180 s | 2 GiB | half-clients/candidate and half-clients/STATIC_SOURCE_INDEX.json |
| bfloat16-fill | bfloat16_capacity_owner_source_r47_v2/APPLY_SOURCE.py | 180 s | 2 GiB | bfloat16-fill/candidate and bfloat16-fill/STATIC_SOURCE_INDEX.json |
| half-channels-last | half_channels_last_direct_cast_source_r47_v1/APPLY_SOURCE.py | 180 s | 2 GiB | half-channels-last/candidate and half-channels-last/STATIC_SOURCE_INDEX.json |
| half-complex | half_complex_source_draft_r47_v1/APPLY.py | 180 s | 2 GiB | half-complex/assembly and half-complex/STATIC_SOURCE_INDEX.json |
| generic-fill | tocopy_generic_nograd_fill_r47_v1/APPLY_SOURCE.py | 180 s | 2 GiB | generic-fill/candidate and generic-fill/STATIC_SOURCE_INDEX.json |

All entries above are under tools/current_runtime/. The four half reconstruction
budgets are verified against the complete original public resource documents and
their selectors. The CDE parent, recovery and unified-client budgets are verified
against the exact original published supervisor call sites. The combined-source,
unified-half-clients, bfloat16-fill and half-channels-last budgets are explicit
new-stage declarations. The last two stages additionally verify their complete
package DECLARED_CLI.json budgets. None is a historical execution receipt.
Relative to published CI13 at 5475867f9ca08c4a7a192796fdee896b0e489c32, only the
stage-7 script path changes. All thirteen stages retain their complete arguments,
dependencies, output paths, expected status and wall/memory budgets; the other
twelve commands and all 85 existing repository input pins remain unchanged.
Seven V3 and seven V4 package members add 14 exact inputs, for 99 in total.
The corrected entry retains the original 180-second/2-GiB declaration.
The thirteen product-stage deadlines still sum to 2,640 seconds.

The workflow job deadline is 50 minutes, including checkout, the unchanged
supervisor's bounded stop grace, output indexing and artifact upload. This does
not extend any product-stage wall or memory limit.

## Source and client checks

The fixed published commands retain their original complete source and client
forward/inverse checks. The combined-source CLI verifies both composition orders,
the fixed 18,797-byte builder, all 82 source members, 64 units, existing ABIs and
all 14 original limits. The last client materializer independently executes the
same original source gate, validates all 28 Python client files and both orders
of the frontend/backward edit union, and emits the source and client indexes only
after its final input checks.

After stage 9, the runner verifies all 110 pre-fill integrated output files. Every one of the 82
source files must be byte-equal to the combined-source output. The 28 standalone
client outputs must equal the corresponding files in the integrated candidate.
The stage 7 and stage 9 source indexes must have identical counts and original
limit values.

Stage 9 preserves the original assertion that every source82 byte equals the
stage 7 combined-source output. Stage 10 then checks its own limited source
change: runtime.hepta, manifest.json and units/resize_inplace_storage_v1.hepta.
Only native_f32_nograd_fill_admit_v1 changes. All 28 clients must remain
byte-identical to stage 9. The stage retains its exact whole source inverse,
its original before/after source gates, and its two-block/seventeen-instruction/
one-external-call increment. The stage 9 same82 assertion is not applied to this
intentional three-file repair.

Stage 11 uses the stage 10 candidate and exact stage 10 source index as its base.
It permits five source changes: runtime.hepta, manifest.json and the owning
normalization_cast_forward_r46_v1, normalization_cast_low_r46_v1 and
f32_f64_fill_joint_partition_r40_v1_extra_1 units. Only the three complete fixed
functions change, adding nine blocks and 117 instructions with no new function.
The original source checks still cover all 64 units and every original limit.
Any missing import uses the existing aggregate function's complete ABI; the
entry rejects a new dependency into scan19.

The runner independently rereads all 110 before/after members and checks that
only matching and canonical heptatorch/_tensor.py change among the 28 clients.
It checks their complete fixed file pins, applies and reverses the whole
5,021-to-6,230-byte .to method replacement, and requires the other 26 files to
remain byte-identical. All 28 original and candidate client files are AST parsed.
The format report must bind its original parent and final source gates to both
actual indexes, with matching counts and original14 limits. The 9,174-byte
complex native sibling and complex frontend target extension remain disabled in
stage 11. Stage 12 is the separate, explicit complex extension described below.

The pre-fill integrated layout remains available:

~~~text
OUTPUT/half-clients/candidate/source82/
OUTPUT/half-clients/candidate/client14/
OUTPUT/half-clients/candidate/canonical-client14/
OUTPUT/half-clients/STATIC_SOURCE_INDEX.json
OUTPUT/half-clients/CLIENT_INDEX.json
~~~

The standalone canonical client directory is
OUTPUT/half-clients/canonical_client14; the candidate directory uses the hyphenated
canonical-client14 spelling. INPUTS.json records those CLI arguments explicitly.

The post-fill and post-format products remain OUTPUT/bfloat16-fill/candidate and
OUTPUT/half-channels-last/candidate, each with its own STATIC_SOURCE_INDEX.json.
The original stage 9 same82 check and stage 10 three-file/all28-equal check remain
intact.

Stage 12 consumes the stage 11 assembly and its exact index. Its explicit
--base-index-sha256 argument is derived from a complete read of that same index;
the actual control records the input path, bytes and digest. The runner replays
the entire source edit journal in both directions, checks every complete function
preimage and ABI, the pure-helper relocation and seven new helpers, and the two
complete frontend inverses. All 82 source files and 28 client files are reread.
The original 18,797-byte builder executes the source gate before and after within
the package's bounded stage. Its output is OUTPUT/half-complex/assembly.

Stage 13 consumes that actual assembly and unmodified complex index. The published
generic entry explicitly reads the complex schema's nested counts and rejects
contradictory flat counts; CI does not rewrite or fabricate an index. The runner
fully decompresses and validates the complete source/client inverse, replays all
source splice operations forward and backward, and checks the exact five changed
source members, three function bodies, one declared owner relocation and all 28
unchanged clients. The exact increment is 19 blocks and 123 instructions, with
no new function. Both original64/14 source gates bind their counts to the actual
before/after indexes. The final product is OUTPUT/generic-fill/candidate with
source82/client14/canonical-client14 and its distinct STATIC_SOURCE_INDEX.json.

FINAL_REPORT.json retains before_fill_integration, after_fill_integration,
after_format_integration, after_complex_integration and
after_generic_fill_integration separately. integration points to the last
successful collected stage. No index inherits a native result.

## Failure and artifact handling

Global identity, manifest or fixed-input failures stop execution before products
are run. During stage execution, an unsuccessful stage is recorded as FAIL.
Dependent stages are recorded as SKIPPED_DEPENDENCY; independent branches continue.
Neither a failure nor a skipped dependency can result in an overall pass.
The complete prior nine-stage control inverse, inputs, workflow and handoff
are retained in PRESERVED_NINE_STAGE_PREPARATION.json. That preparation was never
executed or published as a workflow; it is not labeled a failed experiment.
PRESERVED_TEN_STAGE_REVISION.json retains the prior ten-stage history.
PRESERVED_ELEVEN_STAGE_REVISION.json preserves the complete published CI11 revision
without alteration. PRESERVED_THIRTEEN_STAGE_REVISION.json retains the full initial
CI13 revision and its original11 proof. PRESERVED_SAVED_AXIS_STAGE7_REVISION.json
also preserves the full published V2 stage-7 control revision.
PRESERVED_SUPPORT_STAGE7_REVISION.json retains the full V4 stage-7 successor
and its complete runner, inputs, README and workflow forward/inverse record.
CONTROL_REVISION.json records a second independent change from that V4 runner:
only the stage-10 script is rebound to the BF16 capacity-owner sibling. Preflight
replays the first complete control inverse and checks both exact stage contracts.
All other 12 commands, arguments, dependencies, outputs, statuses and budgets are
unchanged. The prior 99 repository inputs are retained and 10 sibling-package
files are added. The original product files, source helper, cgroup runner and
observer remain unchanged.

The sibling source entry pins all eleven current view preimages. Its corrected
rankn_views_tensor adds one half_edge block carrying the original axis buffer and
two raw arguments. The other 30 current blocks and all nine saved-parameter blocks
remain byte-identical. The original two-parent composition, 16,915-byte local,
7,450-byte low-scatter union and original64/14 source gate remain required. The
source stage report must bind the exact corrected function pair; a successful
process without that report binding does not pass the CI stage.

The new capacity projection retains all HIA bodies and ABIs while moving exactly
three existing definitions between four units. Its four complete postimages and
actual unit metrics must match the source specification. V4 reads both pinned
support units in full. Only their exports can satisfy external calls; support-private
names stay local. All 64 import ABIs, complete provider dependencies and original
capacity checks remain required. CI binds the actual support-resolution fact,
original global-export count, and both support source files in addition to the
existing saved-axis and complete-source report. The earlier V2 capacity failure
and V3 support-lookup failure remain separate records; they do not count as passing
source or native execution.

The BF16 sibling keeps all four complete resize-owner corner texts. It replays
the seven original relocation steps and the seven projected steps in both
directions and proves they commute with the unchanged BF16 body edit. CI requires
the actual before/after owner bytes to match the two relocated corners, the exact
reported composition fact, and the complete source82 inverse with all 28 client
identities unchanged. The same original64/14 gate runs inside the 180-second,
2-GiB stage. Neither the published static check nor a separate operator run is
substituted for the CI stage's own result.

Every attempted stage retains its exact control, supervisor request, launch,
stdout, stderr, observed cgroup and actual receipt when available. Stage-control
exceptions retain their type, complete text and traceback. The original helper
terminates only the service and process group created for that attempt when
its bounded wait fails.

The workflow uses always() to upload the entire output directory, including
hidden files and partial failures, even if the runner or artifact index fails.
No source, client, log, original control or failure output is deleted.
ARTIFACT_INDEX.json records every prior output file by path, complete bytes and
SHA256; it explicitly excludes itself and the final report. FINAL_REPORT.json
points to that index and records each stage's disposition. Artifact retention
is 14 days.

## Qualification boundary

There is no HIA cold build, linker run, Torch run, native process, original12
qualification, original318 qualification, original2819 or full3043 qualification,
or new numerical comparison here.
The old 822e build document remains unavailable and no per-object cold comparison
is claimed. Source-only checking cannot establish a new native image size or
native behavior. Full SOURCE admission remains null.

Historical reports decoded by the published materializers remain historical
records. Their scores and old compiler/native receipts are not transferred to
this new source/client combination. An old pending job or missing raw artifact
is not repaired by this workflow.

The construction review for this CI used complete Git blob readback and JavaScript
identity/control checks. No local Python execution environment was available
during construction. Actual Python/source-stage results must come from the new
workflow's own receipts after publication.
