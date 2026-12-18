# Current3392 complete native build gate

This gate builds the exact 3392-function source identified by 6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f
(11120421 bytes). It starts from the independently published production
composer and whole 62-unit source plan. The source stage actually executes that
Python checker, including the original 65-unit refusal, full source/body/ABI/call
checks, and the independent unchanged source builder.

The fixed base is 6c31c2b753f923276a2e9138709f6cb3974bcfda; the fixed Hepta bootstrap source is
f33d8da316de8fdf27b504371f1a5310997ff548. All 215 original base files remain byte pinned.
The original compiler, input32 and image16 linker are rebuilt. No native object,
compiler or previous report is reused as a result.

Two fresh source partitions and native builds use the original source, object,
signature, block, instruction, module, link input, image and stack limits. Each
native child still has the original 120-second limit, each supervised stage
1800 seconds, and each original toolchain phase 600 seconds. The compiler/linker
calls record the exact arguments, environment, working directory and complete
tool identity used by the original call. The original whole native checker
validates both builds, their objects, complete streams, EOFs and unchanged inputs.

There are 62 compiler invocations and one linker per build: 124 independently
produced objects and 126 compiler/linker children in total. Full image, request,
runtime, manifest and object bytes must match across both cold builds and have
distinct physical files. Every attempted toolchain input is retained. The
archive preserves complete payloads and modes and reads back every member.
Complete bounded proof reports are also exported to the job log; this does not
substitute for host receipt of the archive's binary payloads.

This workflow qualifies only the exact cold build. It does not execute the
generated application or Torch, assert numerical qualification, change the
default runtime, or close the full PyTorch rewrite. Application replay is a
separate required gate. Earlier failures retain their original classification.

## Run

Use CPython 3.12 with `-I -S -B` and the fixed baseline/upstream checkouts.
Invoke `run.py` sequentially with phases `source`, `toolchain`, `linker32`,
`linker16`, and `cold`, passing the same canonical `--base`, `--upstream`
and new `--root`. Run `custody` after the attempt, including a failed attempt.
The workflow verifies every receiving source and contract pin before any phase.
