# Caller 2044 pinned-toolchain cold discovery

Unexecuted draft. No HIA product body, native gate, reference observation, ref, H job, or CI run was changed.

## Invocation

Run `python3.12 -I -S -B tools/ci/caller2044_cold_discovery_v1/build.py` with all five required options: `--repository`, `--source`, `--source-sha256`, `--source-bytes`, and `--output`. Paths are explicit. Output must be fresh, outside the repository, under an existing canonical parent. Real argv/orig_argv are retained.

## Source boundary

The complete 6,410,456-byte parent is 2808d23945b9cae1e87642e9740d0776c097aa25 / SHA256 2280f308744eca43f5901f0143dbdd088b1c30b016bd49705a7fbdb2c5a1cf08. Only typed_autograd217_backward may differ; its old complete body is 2,689 bytes / SHA256 54aeb78e2687c9c876a10d5ee941c608879e8b858d0d3e1ef60727486485e376.
All 2044 function names/order, caller signature/effects, the other 2043 whole bodies, non-caller source bytes, and exact nine external bindings stay unchanged. Both whole-source replacement directions are checked. 2043 counts unchanged functions; it is not a caller name. No candidate source or ELF is activated here. The official four-case and extra 12-case observations must determine the product change.

## Toolchain and build

The fixed archive is read in full and all 3545 members / 203,093,993 payload bytes are streamed. Only the complete compiler and linker payloads matching frozen size/SHA are written as new 0500 single-link tools. Historical application ELFs and objects are not extracted or executed. The embedded manifest is verified as an archive member; its computed Git SHA is not claimed as a separately retrievable blob. This is a pinned-toolchain build, not a toolchain bootstrap.
The original seven source inputs plus two unchanged artifact readers are preserved. The original partition must actually yield 37 units. The original builder produces 37 fresh objects plus one link, then the full reader binds 117 artifacts and complete process streams. Exact generated partition files and all 43 builder inputs have whole-byte/metadata before-after bindings.
Limits remain 1536 MiB address space, 900 CPU seconds per process, 64 MiB per file, initial free space 512 MiB, image 8 MiB, linker input 32 MiB, original stack limits, tool timeout 120 seconds, and supervised partition/cold timeouts 60/1800 seconds. Profile is combined2044_v1.

## Output and failure

Success is only PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY. It saves actual source/ELF identities, complete source inverse, member census, original embedded manifest, fresh tools, partition/build files, original receipts/streams, all input records, and all 117 artifact bindings. No guessed or previous ELF/object digest is used. Later exact native gates must bind these new actual results.
Failures keep partial output and original receipts, write failure.json when possible, and propagate the failure. No retry, cleanup, deletion, old-object reuse, candidate invocation, or Torch invocation occurs. Failures before output creation remain in the caller's stderr/terminal evidence.

## Current validation boundary

Complete code and frozen interfaces were manually read; V8 verifies full hashes and the existing reader's reversible adaptation. No Python AST, archive decompression, compiler, linker, candidate, Torch, H, or CI execution has occurred for this draft. The whole 37,470-byte helper was actual Git before the store reset and was recovered unchanged. Unpersisted local assembly intermediates were lost and are not claimed as durable evidence.
