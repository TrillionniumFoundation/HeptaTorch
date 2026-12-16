# Cumulative HIA runtime 2506

The fixed Linux x86-64 CPU image has passed its complete hosted core,
layout and four graph populations, plus the local Current35 training gate
and complete raw-state replay. The six hosted jobs completed successfully
and uploaded all original evidence. Their independent local artifact
readback is tracked separately from the successful execution.

The number 2506 counts HIA functions in this composition. It is not a
count of completed PyTorch API contracts.

## One reproducible native image

The [unified build entry](../tools/runtime_cli/README.md) selects
`--profile extensions2506`. Its nine source stages combine rank-N rounding,
mixed-dtype joins, the legacy F64 rounding repair, read-only validation,
argmin/argmax, typed copying, any/all, chained-layout autograd and
differentiable F32 clone. The complete original chain2414 ancestry remains
part of the build contract.

| Product | Complete identity |
| --- | --- |
| HIA source | `e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14` |
| Native ELF | `cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1` |
| Source size | 7,813,438 bytes; 2,506 functions |
| Native size | 9,420,800 bytes; 45 separately compiled units |
| Fixed compiler source | Hepta `f33d8da316de8fdf27b504371f1a5310997ff548` |

The isolated composition and nine-stage CLI produced identical complete
ELFs in independent cold builds. The CLI readback checks all 93 bound build
inputs. Each hosted job independently reconstructed its toolchain, ancestry
and cumulative image. The [CLI readback](../tools/current_runtime/rankn_extensions_v4/native-cli-readback-v1.json)
and [builder](../tools/current_runtime/rankn_extensions_v4/build.py) retain
the original compiler, linker, input and ancestry requirements.

## Actual execution on this image

All rows below concern the exact source and ELF above. Original populations
and separate controls retain their original predicates.

| Gate | Completed execution scope | Record |
| --- | --- | --- |
| Rounding | 322 original recipes, 12 retained-view cases, 2,004 calls, 78 refusals, six real allocation failures and 12 smaller-request recoveries | [Same-image arithmetic](../tests/rankn_extensions_v4/README.md) |
| Join and promotion | 658 original cases, 37 controls, six lifetime cases, six allocation failures and recoveries | [Same-image arithmetic](../tests/rankn_extensions_v4/README.md) |
| Legacy F64 rounding | 92 original cases, 368 calls, 12 controls and 92 stale refusals | [Same-image arithmetic](../tests/rankn_extensions_v4/README.md) |
| Argmin/argmax, any/all and typed copy | All 766, 959 and 1,738 original cases against fresh actual Torch references | [Successful hosted core job](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49807103956/job/153454005555) |
| Differentiable clone | 260 recipes, 1,040 backward calls, 12 mutation cases, four lifetime cases, 32 protocol refusals, two real allocation failures and two same-process identical-request recoveries | [Clone qualification](../tests/rankn_clone_composed_v1/qualification.json); repeated by the hosted core job |
| Clone/layout interaction | 12 accepted cases and 48 actual backward comparisons; six expanded-intermediate and four clone-as-layout-base cases produce 26 complete rollback refusals | [Cross-entry qualification](../tests/rankn_clone_composed_v1/README.md); repeated by the hosted core job |
| Chained layouts | Complete 1,692 cases, 3,816 view constructions, 6,768 backward calls, 1,692 gradient clears, 822 alias mutations, 13,098 prefix rollbacks and 13,098 stale refusals; zero mismatches; complete pure raw replay | [Successful hosted layout job](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49807103956/job/153454006041) |
| Four original graph populations | All 112 + 1,032 + 60 + 2,088 cases, each with fresh actual references and complete native/raw replay | [Four successful hosted jobs](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49809436989) |
| Current35 training | 35 original cases, 6,344 frames, 2,590,274 comparisons, eleven provenance checks, four positive and eighteen negative controls | [Complete same-image result](../tests/rankn_extensions_current35_v3/result-v1.json) |
| Original Bool27 and Integral24 groups | 51 numerical cases, 65 sessions, 20,603 frames, 41,206 complete Owner endpoint checks and 949 rollbacks; original dtype-failure classifications retained | [Complete original-group qualification](../tests/rankn_extensions_legacy_v1/qualification-v1.md) |
| Additional graph protocol controls | 39 frames, 49 complete Owner observations and 22 rollbacks, with separate pure raw replay | [Separate controls](../tests/rankn_extensions_autograd_v3/controls-result-v1.json) |

The four graph populations total **3,292 cases, 13,168 backward calls,
3,292 gradient clears, 21,096 prefix rollbacks and 18,776 stale refusals,
with zero mismatches**. These are actual2506 executions. The preceding
exact2455 executions remain separate historical records.

Current35 also passed complete raw replay of 6,322 unique snapshots,
12,688 endpoint checks and 160,530,104 canonical bytes. Both independent
corruption controls rejected their modified copies; the original execution
remained unchanged. The complete nine source compositions, 3,109 bound
inputs, 141 native products and all 45 units matched before and after the
run. The 283 original optimizer Version differences remain explicitly
recorded. The original failed 44-versus-45-unit metadata attempt is retained
alongside the successful fresh attempt.

The local clone and cross-entry executions retain 7,469 frames, 9,787
complete Owner observations and 3,813 raw state replays across 66 sessions.
Their bounded F32 rank-5-through-64 graph domain is unchanged. The local
arithmetic suites used the actual CLI ELF and their original pinned
references. The hosted jobs collected fresh references independently.

## Hosted records and artifact custody

The [hosted completion record](../tools/ci/composed2506-hosted-completion-v1.json)
binds six successful job identities, their exact checkout commits, complete
decoded job logs, terminal gate records, runner archive readback results,
and the six original uploaded artifact identities.

The [core/layout workflow](../.github/workflows/hia-composed2506.yml) and
[four-population graph workflow](../.github/workflows/hia-composed2506-graphs.yml)
independently build the fixed toolchain and ancestry. The layout job also
builds the original isolated2484 parent required by its unchanged reader.
Each artifact contains complete process streams, cold products, original
references and raw Owner observations. The installed oracle prefix is
excluded explicitly; the reference results and their custody records remain.

The original core job in run
[49798977731](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49798977731)
completed its native stages but failed artifact upload because a Linux
filename contained a colon. Its failure and complete decoded log remain
preserved in the [original upload-failure record](../tools/ci/composed2506-upload-failure-v1.json).
The later jobs preserve original names inside a fully verified PAX/gzip
archive and all six uploads succeeded.

The completed original ZIPs are 558–686 MB. Large direct connector downloads
returned transport errors while a small artifact download succeeded.
A separate read-only transport step splits the exact original ZIP bytes;
it does not rerun or modify numerical tests. Until their reconstruction and
independent full member readback complete locally, that custody step remains
open. The full decoded completion logs have already been saved separately.

## The minimum/maximum successor

The [extensions2527 profile](../tools/current_runtime/rankn_extensions_v5/README.md)
appends native minimum/maximum to this image. Its two independent 45-unit
cold builds produce identical source and ELF bytes. Its own
[actual minimum/maximum gate](../tests/rankn_minmax_v1/evidence/result-v1.json)
passed all 1,029 cases, 2,058 calls and 598,784 exact compared elements,
plus ownership, refusal, rollback and eight real allocation-failure checks.

The minimum/maximum results qualify that successor's stated forward
population. The2506 integration rows above remain bound to2506 until each
inherited population is independently executed on the successor.

## Remaining full rewrite work

The authoritative [whole-PyTorch acceptance contract](../compatibility/full-acceptance.json)
remains **HOLD**. All 2,590 frozen native declarations, 688 derivative
declarations and 17 complete subsystem contracts still require their full
backend, dtype, layout, shape and API qualifications.

Current35 is one group in the original800 image's complete35-group,
16,365-case baseline. Bool27 and Integral24 have now independently completed
their original native gates and full pure Owner readers on2506. Their four
historical dtype-contract failures per group remain visible in the original
reports, and the original outer historical qualifiers are unchanged. These
three groups account for 86 original cases; the other32 historical groups
and16,279 cases require their own same-image execution and complete readers.
The interrupted Integral24 attempt remains recorded separately from the
fresh full successful run.

Other open areas include full frontend/dispatch behavior, general and
higher-order differentiation, serialization, accelerator backends,
distributed execution, graph compilation/export, data pipelines and full
platform packaging. The default runtime and complete-contract counters
are unchanged by these finite CPU execution results.
