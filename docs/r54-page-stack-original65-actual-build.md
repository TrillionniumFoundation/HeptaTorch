# Actual original65 build with the page-rounded-stack linker

The page-rounded-stack HIA linker has now built the complete current application through the original 64 compiler processes and one linker process. Actual job `1a2c77422d1-49c7-23af7` completed in 20.114168438 seconds with exit 0, no timeout, complete 875-byte stdout and empty stderr. All 65 original process records, their input/output hashes and EOF facts pass. This is a fresh build: no previous objects are reused.

## Exact application change

The physical HIA source remains `1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755`, with 4,470 functions, 44,359 blocks, 211,317 instructions, 26,477 external calls and 64 units. The complete 110 source identities and all 14 original limits are checked. All 64 complete object records and the entire stack proof equal the prior build.

The application image is 16,773,120 bytes, SHA-256 `da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d`. The complete image was read during the actual controller run and compared byte-for-byte to the prior `a124e74c...` image with exactly four u32 substitutions:

| Image offset | Prior value | Current value | Meaning |
| --- | ---: | ---: | --- |
| 248 | 8,396,800 | 479,232 | Stack mapping length |
| 305 | 8,396,800 | 479,232 | Saved mapping length |
| 317 | 8,388,608 | 471,040 | Usable stack protection length |
| 353 | 8,392,704 | 475,136 | Initial stack top offset |

Every other image byte is identical. The full inverse restores the original image. The calculated maximum stack path remains 464,224 bytes and exact required stack remains 468,320 bytes. Page rounding gives 471,040 usable bytes plus two 4,096-byte guard pages, below the unchanged 8 MiB stack upper bound. The exact proved requirement at image offset 372 remains unchanged.

## Executed source and tool binding

The derived runtime builder changes only the `LINKER` digest literal from `63ccc847...` to the actual `9bfa0583...` linker. Its 11 original function bodies and all algorithms are preserved. The real copied file retains the original `tools/current_runtime/build.py` layout and the byte-identical `tools/stack_budget/inspect_stack.py`; its `__file__` and root expression refer to those actual installed files. The complete builder, current controller, cumulative original controller, installer, request and launch inverses are retained and independently replayed by the root.

Before control publication, the installer re-reads all 53 retained files and 15 inputs of the actual four-process linker build, all 12 original bootstrap members and all three original H process receipts. Its actual job `1a2c772fde9-49c7-23abc` exited 0 and published exactly 13 payload files and five evidence files. The new original65 controller repeats that complete authority check and verifies the full application source again. The original 600-second / 4 GiB / nice 0 outer build and per-tool 120-second deadlines remain unchanged.

The retained actual report is 193,769 bytes, SHA-256 `53c5059066078c23653e8aa8ec7169dc2f2d1eb82ecf077c62a41bce1f6c57a2`. Complete build, product readback, actual linker authority, executed-builder relation and full image relation reports are included, together with original MCP evidence. The next gates are the new image's complete machine checks and the original731/1068 numerical and resource suites, including the unchanged 24 MiB address-space test. Neither numerical acceptance nor whole PyTorch completion is inferred from this build.
