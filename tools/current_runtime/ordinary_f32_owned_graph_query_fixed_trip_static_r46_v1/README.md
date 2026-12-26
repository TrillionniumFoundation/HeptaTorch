# Owned graph query: fixed-trip local static package

This package preserves one measured optimization of `native_f32_owned_graph_query_r46_v1` in the frozen 4410 owner27. It expands the existing six-read metadata loop and ten-write protocol loop. The other 50 query blocks and 112 complete owner definitions are unchanged. No helper, signature, import, export, owner, or public API was added.

## Run the declared finite replay

Use standard CPython 3.10 or later. From this package directory, run:

```sh
python3 -I -B -S replay_local_static.py --output /absolute/path/to/a/new/output
```

The output directory must not exist and must be outside this package. The command replays the original transform and inverse, calls the unchanged independent verifier with the unchanged typed symbolic engine, checks complete owner and control inverses, and decodes and inspects the two recorded ELF objects. It creates a local report and copies the verified candidate owner, function, and effect proof. It does not compile an object or execute a native program, source admission, cold build, Torch, GC, or a linker.

The original JavaScript review and its recorded result are also retained as evidence. The declared CLI uses the exact original Python verifier and does not claim to rerun the original orchestration-specific JavaScript session.

## Recorded measurement

| Quantity | Before | After | Change |
| --- | ---: | ---: | ---: |
| Query text | 52,376 B | 49,424 B | -2,952 B |
| Owner27 text | 836,462 B | 833,510 B | -2,952 B |
| Object bytes | 955,320 B | 952,584 B | -2,736 B |
| External relocations | 958 | 967 | +9 |
| Complete HIA instructions | 7,501 | 7,475 | -26 |
| Blocks | 1,644 | 1,640 | -4 |

The recorded baseline object is byte-identical to the previous object for the same owner and fixed compiler. Both complete object byte strings are stored using zlib/base64. Their hashes, original controller, original resource request, complete runtime records, and ELF symbol metrics remain bound in the evidence. These are historical measurements from their original host and job; local replay does not produce a new measurement.

The original fixed compiler identity is `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`. The measurement retained the original eleven complete control functions, two 120-second compiler limits, a 330-second / 4-GiB outer job, FIFO restrictions, and all fourteen limits. No compiler executable is distributed here.

## Semantics and unchanged boundaries

Every read result remains an independent arbitrary u64 symbol. The verifier compares all ordered opaque events, wrap addresses, boundary values, and every failure prefix for both fixed loops. It assumes neither read stability nor non-aliasing. The remaining arithmetic, error, Saved, lifecycle, and dispatch blocks retain their exact bytes.

This candidate applies to the frozen 4410 owner27 before-image in this package. A separate query8 change is outside this package and was not combined or measured here.

## Original failure and count correction

The first preparation attempt failed because its metadata check compared all call sites with an external relocation count. Its complete six runtime files and full controller/request repair are retained. The corrected counts are 1,576 to 1,590 total call sites, 618 to 623 internal calls, and 958 to 967 external calls.

The first publication attempt also failed before its local CLI ran: its metadata checker compared numeric leaves in traversal order after sorting embedded JSON keys. The repair compares every numeric value by its complete field path. The full failed attempt and all exact controller/request/runner inverses are retained separately.

A separate explicit erratum preserves the static report's original single-result instruction counter. The fixed builder counts all instruction forms and gives 7,501 to 7,475. Neither correction changed the candidate HIA, transform, verifier, or effect proof.

## Evidence layout and identity projection

`LOCK.json` pins every package member. `REPLAY_CONTEXT.json` identifies each exact raw or compressed logical record. `HISTORY.json` binds the four original local preparation/measurement jobs, including the original preparation failure, and the separately labeled first publication failure. No failure is counted as a passing test.

Public job, host, path, and launch-nonce placeholders are consistent across direct text, embedded JSON, hexadecimal streams, and base64 streams. Original private identities and exact pre-projection bytes remain in the private handoff. Numerical values, including large unsigned fields, are preserved. Original control-inverse offsets belong to the original private text; separately labeled public inverses are recomputed from both complete projected endpoints and replayed by the CLI. The source, transform, verifier, parser, symbolic effect proof, and ELF bytes are unmodified.

## Qualification boundary

This is a finite local static package with two recorded owner-object measurements. It is not a full source admission, 65-process cold build, linked-image qualification, or behavior result. The historical 4392 image was 16,863,232 B against the 16,777,216-B limit, a gap of 86,016 B. This isolated owner delta does not establish a new linked image size or close that gap.
