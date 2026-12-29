# Combined C32 source-v1 + query page-cache v1: complete machine readback

Status: `PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY`.

This immutable batch independently qualifies the machine evidence of native
image `b19839bb3ce4b2c0e56bfab04c1d074105546f44b241e86b751f9f9d5e7f5662`.
It does not qualify later C32 clients or query revisions, and does not close full
SOURCE or numerical qualification.

| Item | Recorded result |
| --- | --- |
| Host | `ai395` |
| Actual H job | `1a2bf8eeef4-49c7-f9bd` |
| Reader exit / wrapper exit / H exit | `0 / 0 / 0` |
| Reader wall / CPU time | `1.686757471 / 0.965192899` seconds |
| Execution wrapper wall time | `1.875250052` seconds |
| Reader observed soft/hard address-space limit | `4,294,967,296 / 4,294,967,296` bytes |
| External wall timeout | `600` seconds |
| Complete current source/client files | `110` |
| Original parent files also rechecked | `110` |
| Original units / process records | `64 / 65` |
| Core functions / blocks / instructions | `4,461 / 44,280 / 211,476` |
| All64 functions / blocks / instructions, including support | `4,489 / 44,427 / 212,170` |
| Imported-call occurrences | `26,467` |
| Maximum complete machine stack path | `459,536` bytes |
| Stack required with original reserve | `463,632` bytes |
| Sum of all frames including call overhead | `9,063,264` bytes |
| Native image size / remaining 16-MiB headroom | `16,760,832 / 16,384` bytes |
| All watched inputs unchanged | `true` |
| Full SOURCE / numerical qualification | `null / null` |

## Binding and complete proof

The source index is
`4d03b76299d0d2f726a7a0a25970e02930c8dacc026205b2edf4d0b03cf55a95`;
the aggregate runtime is
`e26aa6b91a5dbfc52793f68720f98289c240abf151974dbc8cd13b44d9391215`.
The original build report is
`fbd1f7079b847d129e1a01a835c0a3c98131445d1654cef2a5456b3314cea881`.

`actual-v1/REPORT.json` is 196,072 bytes, SHA-256
`c51957535d67e0bedb2945712d8eb0b56c51c02f3d5eef4bdbbdf2de45c4820b`.
The complete machine proof is 393,453 compressed bytes, SHA-256
`93cfdfbf89aa8d59da4b3ec3be388ba7282f3e5b8893ade83c3759fa2857b943`.
Its decoded JSON is 3,886,352 bytes, SHA-256
`8777635b51e8924527ff3aed04bb0f7ef7cc2aeef0f1f868d26bbe4f452a2105`.
The decoded proof includes every unit's complete frame records, source call
matrix edges, import/export bindings, and every function's longest-path result.
`LOCAL_COMPLETE_PROOF_REVIEW.json` independently recomputes the complete decoded
graph and checks the execution receipt and full stream identities.

## Resource and process evidence

The current readback directly observes its POSIX soft and hard `RLIMIT_AS`, cwd,
environment and isolation flags. `execution-v1` contains the complete execution
controller, receipt, stdin, stdout and stderr. `transport` retains actual H
launch/status/log records and byte-range transfer identities.

The original cold build completed all 65 processes in 17.752245655 seconds.
Its pinned controller enforces 4 GiB `RLIMIT_AS` through a pre-exec call and a
600-second wait timeout. The cold build did not record child `getrlimit` or
separate runtime argv/cwd/environment audit events. Those facts remain explicitly
unobserved; the original compiler/linker launch contract is established by the
unchanged original builder source. The reader verifies every original process
record against the actual complete source, object, stderr, linker payload and
image bytes. There is no cgroup qualification claim.

No compiler, linker, generated native image or torch runtime was executed by this
readback. Source semantics beyond the fixed builder's envelope/ABI/body/DAG checks
and numerical behavior require their separate full gates.
