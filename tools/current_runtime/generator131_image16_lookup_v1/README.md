# Original Generator 59 + dispatcher 37 on the lookup-hoisted linker

The fresh desktop job `1a284c8fde3-774e-287e` completed the original
59 entry tests and 37 dispatcher tests. Its original numerical runner recorded
96 cases and 110 actual processes: 78 ABI probes, 24 tool-only processes and
8 original Sessions. The separately executed v5 hardware consumer completed
86 matched application-image processes, 888 events, 802 original kernel waits,
9 complete entry frames, 120 hardware writes and an ECHILD terminal drain.
All original case programs, Owner predicates and the 30-second case deadline
remain in force.

## Implementation

The production code is the HIA `f8` lookup change in
`tools/current_runtime/linker_lookup_hoist_v1/`. It preserves the complete
inverse to the prior source and leaves the other 43 functions byte-identical.
Its independently built executable has SHA-256
`02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33`.

`link_production.py` executes one new link of the original 54 objects.
It records zero compilation processes and 54 reused objects. The new whole
application remains SHA-256
`adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15`.
Both old and newly linked trees are checked against the complete fixed source,
all objects, all 25,737 relocations and the original ABI reader. The new tree
has an explicit new link record; its metadata never asserts a new cold build.

`derive.py` reconstructs the two driver adaptations from complete parent
files in `basis/`. The new preparer binds both the original tree and the
fresh production tree, including the actual link process. The new runner
selects that separately linked production tree. It does not alter the
original `run.entry59`, `test_entry.main` or `controls.run` assertions.
The original v5 supervisor and ABI reader are retained byte for byte.

## Actual evidence

The complete desktop pipeline, original numerical report, independent
hardware result, terminal, launch receipt and complete stream receipt are in
`reports/generator131_image16_lookup_v1/desktop-original96-v1/`.
The original numerical report's historical hardware field remains PENDING:
the later independent consumer and supervision terminal supply the completed
hardware result. Historical producer records are not rewritten.

The desktop original root was fully read into an archive of 1,588 original
files (1,589 ZIP members), totaling 393,774,539 original bytes. Its ZIP is
72,636,214 bytes with SHA-256
`5b482736d428ab75154de7f7275c8f443a8ed6731698ec5693ce039cdcc44066`.
Every member's original size, SHA-256, mode and ZIP CRC/EOF was checked,
as was the unchanged physical identity of the source population. The
archive's original desktop location is retained in the preservation receipt;
Library retention is a separate operation whose outcome must be read from
its own receipt.

The earlier desktop job `1a284801b80-774e-24a3` remains a failed run:
the old linker exceeded the unchanged 30-second deadline on its final
reversed 54-object request. The new job is a separately identified execution.
A prior local run also observed 96/110 success, but its three unuploaded
local archives were lost when the temporary filesystem reset. Its
observation is recorded separately from the retained desktop originals.

## Reproduce the driver preparation

Run assertion-enabled Python with isolated imports and bytecode disabled:

```sh
python3 -I -S -B tools/current_runtime/generator131_image16_lookup_v1/derive.py \
  --parents tools/current_runtime/generator131_image16_lookup_v1/basis \
  --output /a/fresh/driver-output
```

The actual desktop pipeline is preserved as `actual-pipeline.py` alongside
the execution reports. It records the precise input locations, whole-file
pins, fresh output directories and complete original launch arguments.
It is an execution record for that desktop environment, not a claim that
those paths exist on other machines.

## Qualification scope

This closes the newly observed entry59 + dispatcher37 stage on this fixed
application image and the independently consumed hardware observation.
The other 35 Generator cases, the full original 35-group application gate,
and broader PyTorch compatibility remain separate work. No full PyTorch
rewrite, full Generator131 qualification or borrowed cold-build result is
asserted by this stage.

