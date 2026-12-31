# Owner journal v11: direct descriptor-word transfer

## Implemented HIA

This candidate extends the published v10 bulk reply/scratch transfer by replacing the two descriptor save/restore word-transfer sites. Each site resolves the original Owner address with the original `object_address`, borrows its source buffer, copies exactly eight bytes with `buffer.copy_range`, and ends the loan. It retains the original `dptr`, descriptor order, page guards, complete header loop, reply/scratch transfer and every other complete function.

The previous source reconstructed a 64-bit integer through `getw` and wrote it back through `putw`; both original helpers contain eight-byte loops. The new operation directly transfers those same eight bytes between the Owner field and its journal slot. The Owner source is now48,153 bytes / `a005f8b06b61c724f46a468469d77eee67e03c94968c28ef021f9396ecee2f8c`. The complete v10 input, both exact source edits and all whole-file identities are preserved.

## Actual original model verification

All52 original complete entry/cut cases passed again, including48 complete wrapper cases and4 adversarial scratch cases. Every original result, Owner, reply and scratch field is equal to the complete v10 proof. The original header boundaries, maximum65,535-word /256-page journal,96 truncated prefixes and2 omitted-domain mutants are retained.

The exact original checker is changed only at its whole candidate source pin. Root independently compares the complete proofs and all other executed body identities. For every original three-live-descriptor entry fixture, each journal transfer replaces exactly3 getw and3 putw calls with3 original object_address calls; the entire remaining call order is equal.

The checker completed in35.2175 seconds under90 CPU seconds /120 wall seconds /2 GiB, exit0 and empty stderr. The full new proof is1,632,463 bytes / `07cca44062bb1a45a46277a5ba7e466907b4753299454ba0436bd3a1375ea6c0`. Its maximum VM instruction count increases from2,097,934 to2,753,284 because this existing interpreter treats getw/putw as primitive cuts while counting the explicit copy setup instructions. That model count is not a native performance measurement.

## Actual diagnostic build and complete bytes

The new Owner object compiled successfully; the diagnostic then linked it with the63 exact original objects and inspected the complete64-object stack graph. Compile and link elapsed times were0.193 and19.749 seconds, with zero exits and empty stderr.

The actual image is16,773,120 bytes / `960523cb702ab9cef4039534bd84b149fbbcb7a9930ba34424d3c6340d724bf4`. Its length equals v10 and retains4,096 bytes below the original16 MiB cap. The longest diagnostic stack path remains467,920 bytes. All14 original resource limits are unchanged. A full fresh65 build and formal machine gate remain separately required.

The eleven original build/model members total55,859,776 bytes. Fourteen exact transport parts preserve all nine unique objects, their complete aliases, compiler/linker inputs and streams, image and full model proof. The packer actually checked complete decompression, exact EOF and every original member against the source bytes. Every published transport part was read back from immutable Git. `RESTORE_BUILD.py` restores the full recorded bytes without starting native execution.

## Current native test state

The separately identified complete copy112 comparison has now actually passed all original112 requests in two AB/BA rounds:448 native processes and215,640 frames, every complete response equal to its original capture, zero exits and empty stderr. Its outer process completed in238.3403 seconds under the original330 worker seconds /420 outer seconds /4 GiB and Nice19 bounds. All original inputs and the native image were checked unchanged. The complete sample and input records are published under `wire-actual/`. The lossless `wire-custody/` package retains all1,464 original files /57,432,774 bytes, including every input and all448 actual stdout/stderr pairs. Its actual packer rechecked complete responses, every member hash, strict decompression and exact EOF. This result is a finite wire diagnostic.

This v11 candidate is separate from the v10 formal workflow and the Owner v9 plus capacity candidate. Canonical current110 and global default selection remain unchanged. Complete original3043, SOURCE, original32 and all seventeen complete PyTorch contracts remain open.

## Files

`candidate/owners.hepta` is the complete HIA implementation. `OWNER_COMPLETE_INVERSE.json` and `CHECKER_PIN_INVERSE.json` retain exact source changes. `ROOT_MODEL_REPORT.json` preserves all52 complete comparisons. `native-build/REPORT.json` and `build-custody/` retain the actual build and every original byte. `BENCHMARK_WIRE.py` retains the original complete population and comparator, changing only the new image identity and diagnostic labels.
