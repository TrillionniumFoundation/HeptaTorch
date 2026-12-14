# Native linker request capacity: 32 MiB

This tool variant raises the native linker's request limit from 8 MiB to
32 MiB so a larger collection of HIA object files can be linked together.
Its application image limit remains 8 MiB, workspace 16 MiB and stack 8 MiB.
The output application startup is unchanged.

The fixed candidate ELF is 450,560 bytes with SHA-256
`8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417`.
The previous linker is
`761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e`.

## Complete source relationship

`build.py` binds the fixed upstream commit
`f33d8da316de8fdf27b504371f1a5310997ff548`, the complete independent upstream
source contract, the existing compiler, the tool linker and the original
entropy linker source.

The bootstrap authoring changes only its `headers` function to emit the
larger native filter envelope. The entropy source changes one complete
instruction, `f0.v29`, from 8,388,608 to 33,554,432. Both transformations
have complete byte inverses. The production builder performs the original
HIA authoring round trip and compiles four native stages.

`portable.py` is a complete inverse-checked copy of the existing portable
builder with two explicit replacements: the linker SHA-256 and the request
limit. Compiler, object, function, block, instruction, parameter and stack
constraints remain fixed. `portable-derivation.json` records both edits.

## Actual verification

`tests/linker_input32_v1/check.py` validates the two original cold builds,
including all 412 original input byte extents, SHA-256 values and modes.
It independently reconstructs the original input set from the fixed upstream
contract, checks both source inverses, reads every compiler/linker stream,
and compares 18 complete primary files: six root products and three streams
for each of four native processes. Four additional product copies are
checked against their original stdout. The original output files have
distinct single-link inodes; all four process observations differ between
the two builds.

The native control matrix contains 32 actual tool processes:

| Control | Result |
| --- | --- |
| Original 32-object request | Old and new linkers produce identical complete ELF bytes, also equal to the retained original application image |
| 9,025,076-byte, 34-object request | Old linker refuses; new linker reproduces the retained complete 7,229,440-byte ELF |
| Eleven protocol refusal classes, on both tools | All 22 clean refusals match the original native filter contract |
| Invalid requests of 32 MiB minus one, exactly 32 MiB and 32 MiB plus one, on both tools | All six clean refusals match the applicable size or protocol rule |

The eleven protocol classes cover empty input, invalid magic, a short header,
object counts zero and 65, entry lengths zero and 4097, a nonzero reserved
field, a missing entry symbol, a truncated object and a trailing byte.

The unchanged native filter returns status 2 for invalid protocol input and
status 3 for input capacity exhaustion. Refusals have empty stdout and
stderr, a completed process, both EOFs and no timeout. Every actual input,
stdout, stderr and process record is retained. The pure replay command
reconstructs the complete 32-process result from those files.

The invalid boundary controls are refusal tests. They do not prove that a
valid exactly-32-MiB request has been accepted. The positive large-request
result establishes compatibility for the complete retained 9,025,076-byte
request and its exact linked image.

The small ELF SHA-256 is
`6ebc9fa6aa4b6131185633f4414dc7b21192ec9f814c0a7ffa9c8981de8be61e`.
The large ELF SHA-256 is
`32dbd728079a6211b697403b275d0652339115e88db1de0a13cbc0683fce0048`.

## Running the check

Run with `python -I -S -B tests/linker_input32_v1/check.py` and these
required arguments:

- `--first` and `--second`: the two original linker build directories.
- `--old-linker`: the complete fixed previous native linker.
- `--small-request` and `--small-elf`: the complete retained original
  ReLU request and linked image.
- `--large-request` and `--large-elf`: the complete retained
  9,025,076-byte integration request and linked image.
- `--output`: a new evidence directory.

Repeating the same command with `--replay` reads the existing evidence and
starts no native process. The original cold input paths must still be
available for the strict two-build check. Restoring copies of archived
outputs does not create another independent cold build. Process timings and
inode observations are evidence, not cryptographic process attestation.

The compact reports in `tests/linker_input32_v1/reports` bind their
complete original reports by digest. This verification concerns the linker.
It does not execute or qualify the linked HeptaTorch application, its
operators, or the full PyTorch rewrite.
