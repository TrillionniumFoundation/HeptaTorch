# Complex rank-N independent 32-case qualification

This packet preserves the complete frozen fixture, actual Torch 2.15.0+cpu reference, old-image baseline, new-image candidate, binary wire traces, replay results and original process SDK records. It also contains the unchanged original78 source inputs used to establish that the historical assertions were preserved.

The fixture has eight complex64/complex128 owned cases across ranks 5 and 64, distinct real/imaginary values including signed zero, and empty shapes. Twenty-four negative trials cover malformed construction geometry/data and missing or stale handles. The fresh untracked owner query5 positive contract is checked explicitly. Full byte and nine physical-field checks guard inputs; all native sessions require release/audit checks and complete saved-wire replay.

## Offline restoration

Run restore.py with isolated unoptimized Python (-I -S -B), the exact INPUTS SHA-256 printed in RESULTS.md, and an absent absolute output directory whose parent exists. It verifies every carrier layer and every original member before writing. No Torch, native image, compiler or network is used to restore.

## Native reproduction

run.py accepts --inputs-sha256, --restored, --bindings, --products and --output. The restored input directory must be the output of restore.py. --bindings identifies the unchanged thirteen-module client from the root complex-literal source packet. --products identifies a JSON object with image/runtime/manifest/build entries, each with absolute path, bytes and sha256. The image, runtime and manifest must exactly match the fixed candidate; the build report is fully pinned to the explicit caller description. This entry performs no compilation and uses the preserved actual Torch capture as its frozen expected values. The same controller, observer, complete plan, original78 files and native/replay helpers execute unchanged, with paths rebound to the restored material.

The new output must be outside the restored directory. The entry records its actual process request, input JSON, terminal and complete streams, then requires all 32 contracts, all eight Torch cases, complete replay and lifetime checks to pass. Repeating this entry does not add new independent cases.

All original failures remain in the baseline evidence. The original78 mode5 rejection assertion is unchanged. This bounded qualification does not close the full PyTorch rewrite gates.
