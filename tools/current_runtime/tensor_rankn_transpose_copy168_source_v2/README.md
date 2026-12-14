# HIA transpose_copy.int source, wire 168 — v2

This is an inactive HIA source increment over the 1,565-function ownership and overlap-view VJP source. It adds seven functions and changes the command dispatcher, producing 1,572 complete functions. Its CPU domain is rank 5–64, six public dtypes (F32, Bool, I64, F64, F16, BF16), and no autograd. The two signed axes are normalized in order; the operation creates a dense copy with independent Storage and Version ownership, including when both axes are equal.

## Actual status

The complete source and the JavaScript source checks are available here. No formal Python SOURCE process, native compiler, linked runtime, PyTorch reference, or tensor command has run for this increment. API, derivative, and system qualification remains 0/2590, 0/688, and 0/17. The canonical 800-function runtime and its 15 units are not changed by this package.

Version 1 inserted a blank line before each of the seven appended functions. The fixed source parser rejects that full original source at byte 5,119,715. Version 2 removes exactly those seven LF bytes. All 1,572 function bodies and their order remain byte-identical. The original full source, all 24 source-v1 package files, and its manifest are retained in history.

## Reproduction

Run `node checks/run-reproduction.mjs` from any working directory. This reads the complete pinned inputs, regenerates source-v1 from the complete parent and derivation, applies the seven exact edits, reverses them, compares every complete function body, and executes the JavaScript parser/partition model. The original parent reproduces every unit pin in its 30-unit manifest; the original candidate reproduces its parser rejection; the corrected candidate passes the model with 30 units. The checker prints its complete result.

The root reviewer executed these pure JavaScript checks in 74392 ms, and the saved complete result is checks/root-reproduction-result.json. The Node command-line wrapper has been reviewed but has not been executed in this session. Neither that result nor the model substitutes for the unchanged Python parser or native assembler.

The original Python parser and partitioner are preserved under checks for comparison. The model uses source-root-relative unit names used by the source gate; the original partitioner CLI additionally writes its units/ directory. No Python code was run by this reproduction.

## Next execution requirements

Run the operation's own complete SOURCE checks, typed SSA/effects checks, and cold compilation under their fixed limits. Then run the pinned-reference cases, the full command and Owner lifecycle, mutation independence, both release orders, empty-storage cases, and rollback checks. Original geometry evidence covers 54 axis normalizations, 12 layouts, 160 addresses, 16 rejections, 72 typed copies, and four deliberately incorrect variants; it does not execute allocation, commands, or releases. The 144 lifecycle cases in the original validation plan remain planned.

All historical checks retain their original scope. Full source identities, the original parser failure, the complete seven-edit inverse, and reproduction inputs are linked in source-contract.json and manifest.json.
