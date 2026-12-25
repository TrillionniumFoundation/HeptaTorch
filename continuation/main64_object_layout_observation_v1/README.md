# Complete object-layout observations for the fixed 64-object builder

This is a SOURCE-only observational successor to the frozen builder
`75f3101e540c4ea23386a9810b0a5f86e5a6b61a`.
It does not replace the original 4393, 4395 or 4396 producers, write refs, add a
workflow, compile a new object, run the linker, or grant native qualification.

## Exact change and execution order

The complete before and after files differ by two literal insertions. One adds
`observe_object_layout(name, raw, stack_view)` before `main`. The other adds one
call after the original successful object row is appended and before its
existing `save()`:

```python
report["units"][-1]["object_layout_observation"] = observe_object_layout(name, obj, view)
```

The original compiler call, object identity and size gates, and complete fixed
stack-inspector call run first. Every object that reaches the original unit-row
append gets an observation, so a future original 64-object compilation that
reaches the linker will already have saved all 64 observations. An earlier
original compiler or inspector failure keeps its original control flow.

The observation uses the already returned object bytes and inspector values.
It adds no subprocess or file read, does not mutate those bytes, and does not
alter the original link request. The original stack gate, linker invocation,
exit-code and stderr checks, timeout, both streams, success path, and failure
handler are byte-for-byte unchanged. All fourteen limits, tool hashes, manifest
logic and original SOURCE checks are unchanged.

## Recorded data

Each unit's observation includes its complete Git-blob, byte-length and SHA256
identity; the original 64-byte ELF header; every declared section header;
section names, file offsets, sizes, alignments and flags; the complete allocated
subset; and identities of complete file-backed section payloads. All ELF u64
fields are decimal strings. This preserves their exact values independently of
JSON consumers' floating-point number limits.

The existing `.hia.interface` and `.hia.stack` sections retain their complete
eight-word headers, actual extents and payload identities. Canonical length
calculations are recorded alongside actual lengths and fixed-inspector extent
agreement. They are diagnostic observations, not added native acceptance gates
or a prediction of a linked image's size.

Ordinary parser errors are caught inside the observer and become
`OBJECT_ELF_LAYOUT_OBSERVATION_ERROR`, with an error type, message and any
completed observations. They do not raise into or replace the original linker
failure. The observer does not intercept `BaseException` or signal termination.
The existing report-save operations write a larger JSON value; no timing or
report-emission-capacity improvement is claimed.

## Existing evidence used

Only the immutable capture for run 51747926549, job 159973869031, was read.
Its six retained terminal parts reconstruct the exact original terminal. They
contain 16 complete object bodies totaling 474,872 bytes. All 16 were fully
decoded in hosted JavaScript, checked against their three whole identities and
the previously sealed actual observations, and preserved in
`actual-sixteen-object-observations.json`.

Each available object has one allocated `.text` section, alignment 16, and
matching canonical metadata/stack lengths. The other 48 object bodies and the
complete link request remain unavailable. They were not reconstructed.
The original 64 compiler successes, link exit 2, empty stdout/stderr and
`native tool refused: link` report are retained. The earlier conditional
16,912,384-byte image calculation remains an inference, not an observed image or
proof of the first linker rejection.

The new Python observer was not executed or compiled. The existing-byte
decoder and the static full-source inverse were executed in hosted JavaScript.
No synthetic success fixture or new protocol, memory, stress or numerical test
population was introduced.

## Replay and publication

`Function(entryRaw)()(IO,H)` for `review_entry.js` performs the complete bounded
review and requires byte equality with the sealed finding. The reviewer reads
21 complete paths, 2,725,241 bytes, and evaluates 1,346 predicates. The author
ran the sealed entry again and obtained the same full finding.

Fourteen original dependency paths were independently checked against commit
5929f843923d06ba406b0e0f705c3e3425880dfe, tree
f23cd9bbb93d7875ea4f54861678f324adfa4aa8, with exact blob identities and modes.
The new files are an independent candidate. Any later executable producer must
explicitly bind this new builder identity and materialize it in the original
runtime tree layout required by its unchanged relative-path logic. No existing
SOURCE reader or workflow has been silently rebound.

Actual retention of all 64 layouts and subsequent first-rejection diagnosis
require a future explicitly bound run. This package supplies code and complete
existing evidence, not that future run.
