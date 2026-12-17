# Add the original strided216 gates to the complete 2350 CI

This package adds three supervised commands to the existing independent 2350
workflow: the original216 native gate, its complete raw replay, and a combined
qualification binder. All twenty existing step objects and every byte of the
original6660 CI binder remain unchanged. The existing upload paths already
include all new evidence and source files.

## Whole workflow inverse

`workflow-edits.json` declares exactly three inserted steps and two additional
trigger paths. `workflow_inverse.py` verifies the complete proposed workflow,
removes those additions, and checks the SHA256 of the entire original workflow.
It also reconstructs the complete proposed workflow from that recovered
original, checks the exact insertion positions, and verifies the entire
unchanged original CI binder. Every original step has its own complete object
identity in addition to the whole-file inverse.

The original workflow is 22,270 bytes with SHA256
`86f1f54f35f869aeb5f94d0e51088493a472e627593628c8f3180361bbefee1b`.
The proposed 23-step workflow is 23,602 bytes with SHA256
`95be94d4b57ab910164b98b48156191dd4ec2b48f7cdfb4629499d0118164608`.

## Actual command termination

`stage.py` uses the complete frozen native process supervisor, with SHA256
`36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523`.
It retains each exact argv, both complete raw streams, both EOFs, the actual
exit code, process-tree cleanup, and copies of all new producer files. Each
command must exit zero with empty stderr and without forced cleanup or live
descendants. The existing outer Actions shell capture remains unchanged.

The combined binder child cannot know its own future exit. After that child
has actually exited, its supervising parent writes
`overlap-strided-ci-execution.json`, binding the complete combined report and
all three terminal command receipts. The complete original outer Actions step
receipts remain in the existing full artifact as well.

## Combined qualification

The original6660 binder still executes first with all its original predicates.
The added binder reads that complete report and every file in its full input
map again. It then requires the 216 construction and lifetime gate and pure
reader to use the same 2350 source, ELF, paired build, final build proof, and
complete original actual-reference custody. It regenerates both source
inverses, rechecks all cold build inputs and products, and reads every original
216 native file, producer snapshot, case row, and both stage stream records.

The original 216 cases, 42 geometry/lifetime controls, 12 AD refusals, 20
header/geometry refusals, 2,912 frames, 3,269 Owner observations, and 896
rollback frames remain required. The original file census is derived from the
complete recorded inventory, so the full default build route can retain all
of its additional ancestral producers. No local file-count constant replaces
that census.

Every full CI entry point requires
`parent_mode == reconstructed_and_cold_built_2330`. The component review helper
also accepts an explicitly provided parent so that its reader logic can be
checked against existing real local216 evidence. Its result explicitly has
`ci_qualification_claimed == false`; there is no full-CI fallback to that route.

The local source proof and component review do not establish a successful new
GitHub Actions run. This extension remains pending actual execution of the
23-step workflow. The final execution receipt is required before claiming the
three new supervised commands completed on CI.

These gates qualify the original non-AD construction and native lifetime
scope. Their twelve explicit AD refusals remain refusals; the extension does
not implement AD views or claim a complete PyTorch rewrite.
