# Bool2044: one image, three independent finite gates

This workflow binds the exact 6,413,558-byte candidate
`7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a`
to the actual 7,864,320-byte ELF
`061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14`.
The ELF was observed in the two independent cold builds of run 49430117073,
job 152152736557, attempt 1, at commit
`4c1b0cb5f569b7ff26ef995abbd579e28a11c6c5`.
The actual cold master is Git blob
`0ce27139cf2c0939afd1d959eb946c2d772b0ad4`; its ROOT review is
`3f24d984a7263b9f2f3a1b4f24168f1048cd4b47`.
That cold result did not execute the candidate.

The proposed new workflow makes a fresh 37-object build and one link with the
same pinned compiler, linker, parser, partitioner, stack budget, and process
limits. It reads every one of the 117 artifacts before any candidate process,
requires the exact already-observed source/ELF identity, and binds every artifact
again after all gates. Its initial source check freezes 78 files and parses all
55 Python files. No parameter, result, stack, image, or tool-process limit changes.

## Exact entry derivation

The repaired original15-source derivation runs first. Its three corrected inputs
are replay `427f0bc4117336acc52de2a926befd82cac5c347`, contract
`c414ea02219c85e708fa9c27ab4db44af1686303`, and derive
`06d4563780496bb7acdde3e05f4567cd9c31c381`.
The two original missing whitespace failures remain historical failures.

`freeze_autograd_entry.py` reads the entire derived15 package and nine fixed
reference/reader files. Exactly five files receive fourteen source, ELF, or
reader-pin edits. Four files retain every complete function and class body; the
native record reader changes only the literal ELF byte count in its existing
`read_all` predicate. Every edit has an exact whole-file inverse. The resulting
typed package still contains exactly fifteen files. Its separate reference
package contains nine files. These directories contain no extra report files.

The unchanged transpose freezer binds only its three ELF fields in two of eleven
files. Together these generators produce the 35 bodies in
`expected-derived.json`. `verify_integrated.py` checks every complete predicted
body and exact directory population, both derivation reports, and all 117 cold
artifacts. The new source roots are separate from the repository and original
records. The binders write new files with exclusive creation and mode 0444.

## Required finite results

| Family | Native scope | Required independent comparison |
|---|---|---|
| Transpose | Original 72 recipes, both release orders, 144 lifetimes, 145 children including 16 protocol refusals | 9,936 snapshots, all 168,912 fields, zero differences |
| Original typed AD four | Four children, 118 frames, 384 Owner captures, 106 physical snapshots | Full original record replay, 98 common checkpoints, 466 snapshots, all 7,922 fields |
| Separate layout twelve | Twelve children, 168 frames, 588 Owner captures | Full original record replay, 564 snapshots, all 9,588 fields |

All three use the same new image. The existing Bool integer-model correction is
the only numeric-model change in the transpose family. Original four and twelve
numerical, refusal, lifetime, gradient Version, alias, and Owner predicates stay
unchanged. Version or stride observations are never adjusted for comparison.

The 144 and four reference collectors retain the existing fixed official wheel
installation, independent copied interpreter, private lock, and complete
12,567-member checks before and after each collection. The twelve family retains
its complete previously captured 420,122-byte official reference JSONL and frozen
recipes; its new native execution and pure replay are separate results.

A failure in one admitted native family does not silently skip the other
families. Each has an explicit prerequisite condition. The final integrated
verifier requires every result and complete after-execution binding. Missing or
failed reports fail that verifier. All original failed jobs and records remain
unchanged, including the original 480 Bool byte differences.

## CI execution and evidence

Only the new workflow's exact input paths trigger its push job on
`codex/hia-native-20261210-closure`. Existing manual-dispatch syntax is retained;
this preparation did not dispatch a run. The Ubuntu 24.04 / isolated Python 3.12
runner, 180-minute job bound, pinned checkout/upload actions, contents-read
permission, and evidence upload protocol are inherited. In-progress runs are
not canceled; a later pending run in the same concurrency group may replace a
pending run.

Full cold outputs, native frames, compressed Owners, reference custody records,
comparisons, derivation bodies, source inventory, and failure files are archived.
The archive and finalized artifact identity are required even when a prior
product step fails. Artifact availability never converts failure into a pass.

This package is a source-only preparation. V8 whole-source generation and
inverse checks were run. The local executor returned
`No execution environment is selected for this turn.`; local Python AST or
product execution is not claimed. The workflow performs real Python AST checks
before its future build. No old native result is transferred to this candidate,
and no full PyTorch, general DAG, or allocator-exhaustion claim is made.
