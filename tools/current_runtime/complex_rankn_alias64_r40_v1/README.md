# Complex rank-N alias64 and fill16: complete v5 reproduction

This package restores the complete qualified complex runtime, cold-compiles all
42 modules, links the exact qualified image, and runs the unchanged alias64 and
fill16 fixtures through the matching 13-module Python client. Every successful
semantic field and payload byte is compared against preserved actual PyTorch
captures. The input index is `58111d77fa9e7f3f7e1e77026b232a9e31969a6cc938226019e7952bc93a90fc`.

## Run from a repository checkout

Use Python 3.12, a Linux x86-64 environment, and the exact compiler/linker below.
Choose an absent output directory whose parent already exists.

```sh
python3 -I -S -B tools/current_runtime/complex_rankn_alias64_r40_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/new-complex-alias64-output \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --inputs-sha256 58111d77fa9e7f3f7e1e77026b232a9e31969a6cc938226019e7952bc93a90fc
```

Compiler: 729088 bytes, SHA-256
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`.
Linker: 450560 bytes, SHA-256
`63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.

The recipe restores all 59 files: 44 native source files, the matching 13 client
modules, and two build helpers. It starts 42 compiler processes and one linker
process, checks every object against the original qualification, and requires
the complete image to equal 14934016 bytes with SHA-256
`063dbe761f9b46da2a592d63800c4bdc8879916a958e5476731858613c62ed7f`.
No existing objects are reused.

## Exact source derivation

The published `complex_rankn_source_r40_v1` package supplies the complete
58-file basis. Three whole-function deltas modify
`complex_command_refusal_v1`, `complex_same_dtype_view_state_v1`, and
`complex_element_address_v1`. Their original bodies, complete replacements,
ordered call lists, and exact signatures are retained. Reversing the three
changes must reproduce the entire published aggregate byte for byte; all
remaining 3938 functions remain unchanged.

The ordered 42-unit layout incorporates the already published capacity
placement and moves `u1524_rankn_fill_address` and
`rankn_checked_linear_offset` to `scan3920v1_06`. Both moved function bodies
remain unchanged. Full imports are derived from complete call sets, dependency
cycles are rejected by the unchanged builder, and every regenerated module must
match its qualified digest. All 14 compiler limits remain unchanged. The exact
source/ELF external-call census is 32687, leaving 81 entries of capacity.

## Preserved and repeated observations

| Group | Earlier observed result | Final v5 | Exact actual-reference comparison |
| --- | --- | --- | --- |
| alias64 | baseline 32/64; intermediate v1 32/64 | 64/64; all 64 lifetime checks | 32 positive cases, 416 fields, 8162880 payload bytes; 32 malformed packets refused |
| fill16 | intermediate v3 8/16 | 16/16; all 16 lifetime checks | 16 cases, 3296 fields, 7488 payload bytes |
| original 2130 + 14 | Original assertions retained | Passed on the same v5 image | 2134 sessions, 358756 fields, 194354 frames, 206267 commands |

The public recipe runs all 80 alias/fill cases natively, replays every saved wire
frame, and compares complete native/replay observation files. It retains exact
failure records from earlier candidates without changing the frozen fixtures.
The fill tests cover complex64/complex128 at ranks 1, 4, 5, and 64, including leaf
and offset/stride aliases, full backing-storage bytes, metadata, shared versions,
and release/audit behavior.

The preserved original 2130 + 14 run is included in full; that larger regression
is not rerun by this 80-case recipe. Its report, original input descriptions,
full case outputs, references, process records, and native request/response/event
streams are available under `evidence/v5/native2130-v1`.

## Evidence and outputs

The evidence carrier restores 15066 verified members from a 279541760-byte
archive. It includes all original alias baseline/intermediate/final records,
all original fill failure/final records, actual Torch references, the v5 source
and cold-build qualification, shared-predicate review, and the complete original
2130 + 14 records. Each member has its full byte length and SHA-256; captured
source identities retain all nine physical fields. Duplicate native binaries,
objects, and link inputs are separately pinned and rebuilt from the complete
source instead of copied into this carrier. No tensor-case wire stream is
omitted.

Fresh results are written under `source`, `native`, `native64`, `fill16`,
`comparison`, `evidence`, and `phases`, with the final summary in
`report.json`. Actual Torch captures come from version 2.15.0+cpu, git revision
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; the recipe uses those fixed original
bytes and does not execute or depend on Torch. Both original reference scripts
are retained for inspection.

This is a complex rank-N alias/fill increment. It does not promote a default
runtime, close all 17 full-rewrite gates, or claim a complete PyTorch rewrite.
The existing canonical, source33, original35, and F64 entry points remain
independent.
