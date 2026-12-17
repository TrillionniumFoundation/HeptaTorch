# HIA runtime linker: 32 MiB request, 16 MiB image

The original Generator entry test links all runtime objects plus its unchanged
owned-step probe. The current 54-object runtime produces a 13,605,413-byte probe
link request, which exceeds the original runtime linker's 8 MiB input limit.
The original tool exits 3 before producing a program.

This profile extends the actual HIA runtime linker. It changes nine constants
in three of its 44 functions: request and image limits, the minimum workspace,
and all three references to the relocation bitmap. The bitmap moves from its
old 3 MiB base to the disjoint upper half of a 32 MiB workspace. The original
module, object, relocation, stack, and entry-ABI checks remain in place.
The whole original application-header function and all other 41 functions
remain byte identical.

The build first reproduces the original compiler-linked runtime tool byte for
byte. A separate HIA bootstrap changes only its generated headers, providing
32 MiB input/output buffers and a 32 MiB workspace to the new linker. Production
linking is performed by the compiled HIA tools. The generated application's
original 1 MiB buffers, 8 MiB guarded stack, and packed calling convention remain
unchanged. The old runtime linker's own input buffer is 8 MiB; its source
startup.json describes the application it generates.

## Fixed identities

| Item | SHA-256 |
| --- | --- |
| Original runtime tool | 0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7 |
| Original HIA source | b5a409c4beea4fbae09c1b9acec9b0d1b2440ac578bcd9c950d015af2b714cd9 |
| New HIA source before the export declaration | e822bff94e5ea46d1e8ca5a7bd46c1f42b1b91300d53774c308a937c75a1f900 |
| New runtime tool, 421,888 bytes | 083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89 |

The new identity is recorded in native-lock.json. It is not an alias of the
old tool. Consumers must explicitly admit this profile and preserve their
original numerical and ABI-refusal predicates.

## Build

Use the complete fixed bootstrap inputs restored from the archived
differentiable-view-r1 build history. The builder checks all 413 official
authoring-support files against the original whole support contract, both
original authoring-to-HIA reproductions, all six actual native processes,
complete stdin/stdout/stderr, actual process executable bytes, and every bound
input again after execution.

Run Python with assertions and isolation enabled:

    python -I -S -B tools/current_runtime/runtime_linker_image16_v1/build.py \
      --inputs /absolute/fixed-inputs \
      --output /absolute/new-cold-directory \
      --lock tools/current_runtime/runtime_linker_image16_v1/native-lock.json

Use a distinct empty output directory for each execution. The first discovery
build requires explicit --discovery and does not grant a locked identity.

## Retained recovery

A fresh locked cloud build has now independently reproduced the same new
421,888-byte linker and the complete original runtime tool. Its six actual
native processes, all 429 bound inputs, and all generated HIA/startup artifacts
have been preserved in
HeptaTorch_RuntimeLinkerImage16_CompleteNewCold_Originals_v1.zip
(5,232,761 bytes; SHA-256
bcc7a62074098dbfebd71bc8f19aa79eec0bccc60dfb9187c4fae3073bfe5efc).
The Library ID and full post-save readback are in
reports/runtime_linker_image16_v1/new-cold-library-postsave.json.
All 496 ZIP members were reread for exact bytes, modes, CRC and EOF.
This archive contains 495 original files totaling 21,735,295 bytes.
The earlier interrupted observations remain explicitly historical.

The complete generated HIA source is retained at source/linker.hepta.
restore_inputs.py recovers the pinned authoring support and both legacy linker
input profiles from the exact historical Git archive; it checks all 433
selected files and their original modes.

## Observation and recovery status

The cloud discovery and locked builds each completed with the declared new
native identity, and each reproduced the original tool exactly. The new
runtime linker generated the complete 55-object Generator probe; the existing
session linker generated the reversed 54-object service. Both variant readers
reported complete object, relocation, and packed-entry matching.

The workspace disconnected and reset its temporary filesystem before the
complete new raw artifacts were archived. The exact executed source.py and
build.py have been recovered from the original tool text and matched against
their previously observed whole SHA-256 values before publication. The
retained observations are in
reports/runtime_linker_image16_v1/pre-reset-observations.json.
These observations do not substitute for complete original process artifacts.
A separate hosted recovery must retain its own full inputs, executions,
outputs, and archive.

The original full 35-group numerical qualification is still open. The older
three-parameter session linker's separate input capacity also needs admission
before its original wrong-ABI rejection can be exercised on this larger
object population. No exit-2 assertion is replaced with a capacity failure.
