# LogSigmoid: complete actual supervised qualification

The unchanged 1029-function LogSigmoid native image passed three fresh,
supervised execution gates and their independent saved-reference readers.
The original 2,376-case corpus, 1,192 first backwards, 928 direct-leaf cases,
numerical tolerances, NaN and infinity classification, signed-zero predicates,
metadata assertions, and all 29 lifecycle cases remain fixed.

| Gate | Actual scope | Native processes | Frames | Complete Owner snapshots |
| --- | --- | ---: | ---: | ---: |
| Main numerical matrix | 2,376 cases; 1,192 first backwards | 149 | 39,951 | 13,739 |
| Lifecycle and forward allocation | 29 lifecycle/dtype cases; one actual allocation refusal and recovery | 2 | 394 | 265 |
| Backward allocation | Actual address-space limit, refusal, rollback and recovery | 1 | 35 | 16 |
| Total | Three separate supervised gates | 152 | 40,380 | 14,020 |

The two original cold builds independently compiled 1,029 functions in 21
units, with 44 compiler/linker child processes. Both native images have the
same complete bytes. The new numerical and resource runs consumed these
actual images; earlier passes were not transferred to the new records.

## Fixed identities

| Artifact | SHA-256 |
| --- | --- |
| Complete HIA source | f57a127a2dea80fbb9877dde2a5d7db9d04e7482c5bb33572ed63ca050091864 |
| Native ELF, both cold builds | c3cf04c1670c1de8babe8e0a6b0bf2be2a16ce56fdd635987d4a6591d1af3527 |
| First cold-build report | deba42cd3cdcc0f5866f008c2934bd7ad797db218015f8b840f118bad5e9103d |
| Second cold-build report | 57aef2b693b512f86ab97307c48789e9ea068b5a79bf8b69def9817a89a0b72f |
| Original main qualifier | c8c7fd8d1e1dcc4085d387999a69d674ac0880f4c4cea86c87a586e4061f5c60 |
| Fixed case corpus | 69ca27a15dcf8a23c8ac7b14638f764e9a540cbf6abf958d9deaf4fe2a53944b |
| Lifecycle v3 qualifier | 7d3023435e9265ec7115847825097746a2f22d28e3ffd1b021596d026ed1d7bf |
| Lifecycle v3 reader | 3541e6f9670be70ccbc7876e3e5c416f862c451100e42e3a7f0ab3de8d85da1e |
| Lifecycle reader report | 39568c0b98f6ddcc5efb88012c644e957278833701efbfc5e3a3137520f251e4 |
| Backward-resource reader report | fc7f6cb6a83682e3ad6c0f7cdc7cf8037d90fadd40c052b5a0a3343e6a239cda |
| Main reader report | 4d3f5ab214c62fabdcc3c4a29e042903179f7b05053cf26d6c3f6ae530a9e72e |
| Complete three-gate coordinator report | edf1864d4d71dd7e3745c0b98ed5ba15c0d753ac634f395ee00700fcb89eaadb |

The actual coordinator job is `1a25f2c5c2c-10ced-260d`. Each gate was launched
through the original process supervisor, retaining real process identities,
complete command streams, stdout/stderr EOF records, and terminal outcomes.
The independent readers used these captured observations without executing
Torch or the tensor runtime. They preserve the complete original numerical
and lifecycle predicate definitions through explicit source inverses. They
replay saved reference observations; they do not implement a second numerical
specification or establish correctness outside the finite case domains.

## Protocol corrections and retained failures

`LIFECYCLE_PROTOCOL.md` describes two incorrect expectations in the original
lifecycle driver. Released SavedTensor state has diagnostic status 10. Atomic
backward (opcode 29) rolls back the whole Owner; the explicit backward engine
(opcode 58) may retain internal progress while leaving public tensors and
gradients unchanged. A fresh dense/overlap/empty probe established both paths
before the complete lifecycle gate was rerun.

The original invalid-selector fixture also expected status 7 for an unknown
selector. The actual unknown-selector diagnostic is 4. The v3 fixture uses
UINT64_MAX, preserves its valid LogSigmoid prefix, and requires whole-Owner
rollback. The complete original definitions and all declared replacements
remain in the v2 and v3 derivation records. The main numerical observer and
native implementation did not change.

The complete failed `supervised-v1` and `supervised-v2` directories remain
retained. Neither old invocation was reclassified as a pass.

## Physical evidence and scope

The complete originals are under:

    /home/qq/heptatorch-work/20261210-96be4b2d/logsigmoid1029

The record includes `two-cold-v1`, `saved-free-probe-v1`, both failed supervised
runs, and `supervised-v3`. The latter contains 20,766 regular files and
754,691,903 bytes, including all three producers, process envelopes, reference
observations, independent readers, and complete Owner payloads. External fixed
reference installation files remain separately bound dependencies; this is
not a redistribution of the full official Torch installation.

`pack_complete_evidence_v3.py` packages every regular file in those five
directories, retaining exact member bytes and modes and verifying the full
archive by decompression. Publication transport is tracked separately from
execution success. This result qualifies only the fixed Linux x86-64 CPU F32
LogSigmoid candidate and declared domains. It does not promote the combined
1052 candidate, the canonical runtime, or the complete PyTorch surface.
