# Linear F32 control-flow capacity increment

This namespace contains the complete before and after HIA definition of linear, its replayable transform, and a cold-build measurement entrypoint. Its fixed complete 4,374-function parent is commit 35c164a75f5e97e9920a5a6d2776e875879300bc, namespace ordinary_f32_api_conv_frac_adam_r46_v1.

## Source change

The transform changes the terminators of b0, b1, b4, b5 and b11 and removes transparent blocks b2, b6 and b13. The function changes from 40 to 37 blocks. All other retained blocks, including all 21 F64 and shared blocks, remain byte-identical. No helper, import, ABI or client change is introduced.

The symbolic checker preserves arbitrary parameters, ordered opaque operations, path assumptions and error destinations, and reconstructs the entire original function. The portable source gate restores all 2,113 parent members, executes its original nine complete source/client inverse checks, reconstructs all 82 candidate source files and 14 unchanged client files, and proves the complete parent inverse.

The candidate has 4,374 functions and 64 units. Unit scan3920v1_20 has 128 functions, 1,318 blocks and 6,287 instructions. The complete runtime has 44,663 blocks and 208,073 instructions. Original module edges, owners, signatures and all 14 build limits remain fixed.

## Reproduce

Run Python with assertions enabled on x86-64 Linux, using a new output directory:

    python3 -I -B -S tools/current_runtime/ordinary_f32_linear_cfg_capacity_r46_v1/rebuild.py --output /tmp/heptatorch-linear-cfg-source

For actual cold construction, add --build-native and choose another new output directory. The source-only command executes no native compiler, linker or generated application.

The cold command runs the pinned compiler for all 64 units and the pinned linker. It verifies all 65 process records, complete input/output bytes, the ordered link request and 24,053 relocations, and compares all 63 unchanged objects against the fixed parent's exact products. It additionally recompiles the original unit20 once to measure the executable-section delta against an exact baseline object.

The new image's hash, size and headroom are run results. This initial namespace assumes no new image hash. Failure output and partial build records remain in the output directory; the workflow retains them even after a failed check.

## Qualification

This increment covers source transformation and cold construction. The generated application and Torch are not executed. A changed image does not inherit the existing 3,918-case behavior qualification. Combining capacity candidates requires a separate complete source, cold and behavior check. The overall PyTorch rewrite and cumulative capacity blocker remain open. The default runtime and registry are not promoted by this namespace.
