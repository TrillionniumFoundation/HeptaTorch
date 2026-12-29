# Fresh original65 native build

Job `1a2c2936803-49c7-17e20` compiles all 64 source units and links successfully. It exits 0 without timeout, with 718 stdout bytes, empty stderr, both EOFs and durable complete output. The resulting image is exactly **16,777,216 bytes**, SHA-256 `ef0bac929de61c3b944a0634563ae1dcea03277009a3e652485662ace674517b`. It meets the unchanged **16 MiB** maximum with zero remaining headroom.

Build time is 17.686800406 seconds. The original tool/controller/outer limits remain 120/900/1100 seconds, with 4 GiB outer memory and all fourteen build limits unchanged. No objects are reused.

Root independently joins all 115 before/after inputs, all 110 selected source files, all 70 builder inputs, 64 source/object/process/custody records, all 65 successful process EOFs, the linker output and native image identity. The exact source index is `bd848a96…`. Complete records and the full independent 150,444-byte join are included. The complete 207-member archive remains preserved on the execution host; its Git transport is separately pending.

The [original374 behavioral run](../original374_v2/README.md) is bound to this same image and records 342 passes with 32 failures still open.
