# Unit60 local-call capacity successor — SOURCE handoff

This separate 27-file candidate is based on the published state-copy package
`4c5c9eedd21e52b55906c6ba8a701fdfe112e7bf`. Its 29 production files remain unchanged.
The new production directory is `tools/current_runtime/main3908_state_copy_local_calls_v1`.

## Implemented transformation

Exactly 213 call-target tokens in 49 existing unit60 bodies change: getw 70, getr 49,
putw 74 and reply_error 20. The original getw/getr local forwarders are reused and
excluded from transformation. Two new typed forwarding functions pass all original
arguments in order and return the original result with the original complete effects.
All original function ABIs, call order and multiplicities are preserved by whole-byte
forward/reverse evidence. The 49 transformed bodies are explicitly not claimed unchanged.

The core has 3919 functions, 64 objects, 43,649 calls and 32,545 external sites; the separate
original Owner/probe variant has 43,657 calls and 32,552 external sites. Unit60 contains
59 functions / 133 signatures / 462 blocks / 1,994 instructions and 177,036 bytes. The other
63 whole units retain their original bytes. No compiler, packing, object, source,
relocation or stack limit changes. Strict external-call capacity is 222 / 215 additional
entries for core/probe. The whole new aggregate is 12,858,143 bytes,
SHA-256 e4c9cbbb93e5f7bc1762e172d36a2e1fa8e4c7a305048b9bc28bbec17dff247c.

## Cost and qualification boundary

Each executed transformed site adds an ordinary local call and return. Four complete
original provider bodies and the whole module DAG show no re-entry into unit60 and a
source-level increase of at most one active forwarding frame. Machine stack bytes,
native ELF/object/relocation results, behavior, resources and performance have not
been measured. No runtime speedup, native result or parent image qualification transfers.

Fresh native validation remains mandatory: two original 64-object cold builds, whole
ELF and machine-stack inspection, the original qualification-only 64 Owner/probe image,
all 17 owned-entry processes, 55 cases on each cold image, private pinned Torch 41 and
all 82 complete comparisons. The build contract stays disabled with null source
qualification and image. General copy_, Module loading, casts and broadcasting remain
outside this finite same-dtype/same-shape primitive.

## Exact SOURCE verification

The author replay has three explicit phases and captures every full generated result
before comparing it. It reread 108 complete source objects (79 unique), 24,225,579 bytes:
core 10 reads; graph 30; interfaces 68. All four complete generated outputs are byte-exact:
the unit inverse, 56-check SSA result, 2,254,605-byte aggregate/graph result and 100,019-byte
623-check production review. Replay itself has 132 checks. Original numerical fixtures
were retained without re-running their previous suite.

The separate three-step workflow pins checkout/upload, all 117 inputs and isolated
CPython 3.12. It compiles Python before source import. The original source controls are
preserved and one full-transformer positive plus five specific CPython refusals are
wired. These six controls and CPython/source/native/Torch execution remain pending;
the JavaScript SOURCE replay is not a substitute for them.

## Reproduction

Load the exact `replay-input.json` and `replay.js`, then call:

`replayStateCopyLocalCapacity(input, readWholePin, captureWholeResult, phase)`

The reader receives a complete pin object and label and returns the full original UTF-8
string. The capture callback receives a label and complete result string. Run phases
`core`, `graph`, and `interfaces` separately. The graph input/result use their listed
contiguous parts; do not request their logical aggregate Git IDs as stored objects.

The final production roster and complete derivation contain every new path, whole
before/after source, exact source edits, JSON value/order edits and inverse. Root must
check all new paths are absent at the actual publication head.

## Preserved history

The initial incorrect unit-parser mode was refused before mutation. The production
review later found the copied ELF/observer import hashes still named the parent
common.py; two hash tokens and their complete contract/lock/workflow/document cascade
were corrected, with full original candidates and failure kept. Neither draft was
published or run natively. A separate source restoration supplied a wrong expected
SSA hash; the authoritative parent input and original full response are retained.

A shared-runtime reset interrupted the final ledger storage. Its original outcome
remains UNKNOWN. Complete 404 probes and Root authorization precede a distinct,
once-only same-bytes recovery of the exact ledger and roster. Both new writes were
fully read back. This recovery does not reclassify the original interrupted operation.
