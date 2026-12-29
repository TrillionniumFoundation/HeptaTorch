# Complete all64 machine readback for the channels-layout image

This record binds the existing native `183239e7a406c3a7226d930cb8cbd5afdd72ccf96772cff8dc73bed296ad92e8`
image to runtime `51885f8302c93eb8ff1905dfc690533abca8671640a53b3ae19fc1847099708e`.
The actual readback completed with integer exit **0**, status
`PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY`, in **10.373247389 seconds**
(CPU **5.484573464 seconds**) under the original **600-second / 4-GiB** limits.
The original operator reader independently verified the new process's complete
request, launch, cgroup observation, stdout, stderr, before/after unit state, and
terminal receipt. The retained `operator-v1/RECORD_VERIFICATION.json` establishes
those resource and completion facts.

## Complete physical and machine scope

- All 110 indexed source/client files were read in full, with exact physical
  directory membership and stable file identities.
- The unchanged 18,797-byte builder rechecked all 64 units, exact runtime bodies,
  imports, signatures/effects, module DAG, and the original fourteen limits.
- The original fresh build's 65 child records and full product records were
  compared in full. The original cold operator receipt was independently
  reverified by the unchanged 17,730-byte reader.
- All 64 complete original source snapshots and ELF objects were read and pinned.
  The unchanged 4,962-byte inspector independently decoded every function's stack
  frame and checked every source call-matrix entry against object metadata.
- The complete stack longest path was recalculated across all units. All 64
  objects were reassembled into the exact original linker request, and every
  linker input byte, complete executable byte, empty stderr stream, and tool
  snapshot matched its recorded identity.
- Every observed input was read again at completion and remained unchanged.

| Recomputed property | Value |
| --- | ---: |
| Core functions / blocks / instructions | 4,460 / 44,257 / 211,197 |
| All64 functions / blocks / instructions, including support units | 4,488 / 44,404 / 211,891 |
| Imported call occurrences across all64 | 25,246 |
| Longest machine stack path | 459,408 bytes |
| Required stack including reserve | 463,504 bytes |
| Executable size | 16,748,544 bytes |
| Remaining space under the original 16-MiB image cap | 28,672 bytes |

## Call-count correction

The original diagnostic index `a835a254...` records 25,249 imported calls. The
corrected index `1ece8af1...` changes exactly `external_calls` to 25,246. Every
other field, all 110 physical files, and the source/image bytes are identical.
The machine pass independently recounted the imported occurrences across all
64 parsed units and matched 25,246; it did not infer this total from the four
changed function bodies.

## Complete retained proof

`actual-v1/COMPLETE64_MACHINE_STACK_PROOF.json.zlib` retains every decoded unit,
function record, call matrix, frame, path length, original process record, and
link-payload identity. Its complete decoded length is **3,848,795 bytes**, SHA-256
`2c5f912196e8c9eeb485cc6aca69ccfa2380b8b0fdc98231ae472b6bdf838774`.
The compressed file is **387,856 bytes**, SHA-256
`c9cd91a7889f4de38a16a7a8ad9d34a9fa2d521e70180bae2303fff2f08c4661`.
The downloaded proof was independently decompressed in full and its all64 totals,
65 original process records, and source/image identities were rechecked in
`LOCAL_COMPLETE_PROOF_REVIEW.json`. Root also reran the unchanged longest-path
algorithm over every decoded function and compared the complete per-function
path map in `ROOT_COMPLETE_PROOF_REVIEW.json`.

## Qualification boundary

This is a complete **machine readback of the diagnostic image**. Complete SOURCE
semantic admission and the original3043 numerical acceptance remain open for
this image. Neither compilation nor native tensor execution occurred in this
readback. The existing native behavior records retain their own populations.
The older full pipeline collector, including its requirement of completed
SOURCE admission, remains unchanged in the linked control package; this result
must not be substituted for that prerequisite. Its timing consequently has a
different scope from the earlier c6d8 full pipeline collector.

A later optional two-mutation inspector probe did not yield an authoritative
launch outcome. Its launch, status error and same-identity retirement attempts
are preserved under `transport/`; no mutation-control result is counted. The
completed machine pass above preceded that separate attempted probe. The
original unobserved request must not be replayed.

Control: [channels_layout_machine_readback_r47_v1](../../tools/current_runtime/channels_layout_machine_readback_r47_v1/).
