# Independent full length-two boundary gate for native opcode 215

This package executes all 29,920 fixed Half/BFloat16 boundary cases against the
actual v2 opcode 215 image (1,999 functions), then replays every packet and every
complete physical Owner without starting another executable. The original 24-case
gate, reference, retained capture classes, Owner predicates and ReplaySession are
not modified. No ordinary Python/Torch process acts as the native implementation.

## Exact scope

The actual reference has 1,360 ordered pairs per dtype and 11 layouts, with one
varying zero-stride axis of extent two. Every fresh input storage byte, shape,
stride and offset is preserved, including two-word expanded seeds. All 413,440
reduced lanes and 829,600 whole-gradient words, including untouched positive-zero
base slots, are compared to the actual private reference. The independent integer
model is an additional complete check, not a replacement for the reference.

The model/source/reference packages are separately frozen and bound by full
content identities. Both complete build/ancestor/114-artifact binding and the
complete four-stage private reference custody are checked before and after each
phase. The whole raw reference stream is bound to SHA256
208dfcdb9c87cd149151846b10c8fd3c57942334d20f2b99c1a1b44cb7806bff.

Each case creates a real leaf base, live AD view and independent noAD seed;
executes a valid VJP followed by a late invalid action and checks complete Owner
rollback; executes the successful VJP; compares every output word; checks all
original input-owned bytes, Storage/Version independence and 17 public snapshot
fields; and releases every wrapper/private owner in alternating base-first and
view-first orders using the unchanged retained release predicates.

Native seed/export private noAD view/base fields and zero export Version are
checked as an explicit native normalization contract. Actual reference input
storage/geometry/Version and raw gradient bytes are retained without alteration.
The boundary collector did not collect Torch weakref release histories, so this
gate claims the complete native Owner transitions, not invented Torch histories.

## Fixed batches and complete evidence

There are 484 batches: 21 batches of 64 plus one batch of 16 for each of 22
dtype/layout blocks. Each batch uses one persistent actual native process. The
declared per-case population is 15 exchange frames, 52 complete Owner observations,
67 ordered events, 13 snapshots, one late rollback, one output and four Tensor
creations/releases. The first fixed batch is run and sealed first to verify those
actual denominators and timings. The remaining phase continues every other case;
the total denominator is always 29,920.

The unchanged original CapturedRun retains full requests/responses, ordered
events, complete gzip Owner objects and physical observations. Immediately after
each live batch exits cleanly, the unchanged ReplaySession consumes every raw
frame and every Owner object while the same boundary checks reexecute. Each
completed batch is compressed with a complete member manifest and sealed by
SHA256 and Git blob SHA1 before the next batch. A first-batch result is explicitly
partial and never marked as full qualification.

Run run.py with /usr/bin/python3.12 -I -S -B and the following required arguments:
--repository, --binary, --build-report, --inherited, --reference, --model,
--supervisor, --output and --phase first. The repository is the frozen v2 215 source
directory; inherited is its unchanged common1988 typed-VJP test package;
reference is the separately qualified collection-v1; model is the separately
pinned integer model.py. After the first phase actually completes, use the same
arguments and --phase remaining. Exact source identities must remain unchanged.

All complete source files are staged before execution. The original process-tree
supervisor retains full stdout/stderr, EOF, exit and cleanup records. Each phase
fails closed on any numerical, physical ownership, reference, source, artifact,
protocol, process or replay mismatch. A finite successful corpus does not prove
all input words or all accepted geometries, and does not claim automatic backward
or a complete PyTorch rewrite.
