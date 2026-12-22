# Exact alpha and F64 joint source replay

This opt-in capsule reconstructs exactly 3,905 core functions in 36 units from the fixed F64 no_grad/view parent. Both complete support units, their private names, and the unused dtype_width import are preserved. Source external calls including support are 32,768. All original 14 limits, including the 32,768 relocation limit, are unchanged.

## Rebuild and invert the source

First reconstruct the public F64 parent using tools/current_runtime/f64_no_grad_view_r39_v1/materialize.py. Its source manifest must have SHA256 741eb8cdef88876cd8830321e8f8987667cd3e71f3c2b9ba7f0432eea43e5e91 and runtime SHA256 7e8709870271e8eab224194ae83fb1847aa2e2d47699cc4ce97b6e8aaa43be36.

Run the following with an absent output directory:

    python3 -I -S -B tools/current_runtime/alpha_f64_joint_source_r39_v1/apply.py --basis F64_PARENT/candidate/tools/current_runtime/source --output NEW_JOINT

The result is NEW_JOINT/candidate/tools/current_runtime/source. Its manifest is 7,974 bytes / ef8edff4c0f2a3d39a773216909dd505f9f365c10d604f0e9d700b4f7e827085. Its runtime is 12,787,170 bytes / d6dd57239d9544796a242e1319ef930452cc6adea4c12e39c5c5cf2e7a72cc40. All 40 complete source and helper files must match the fixed output table.

The complete inverse restores all 39 parent source and helper files:

    python3 -I -S -B tools/current_runtime/alpha_f64_joint_source_r39_v1/apply.py --direction reverse --basis NEW_JOINT/candidate/tools/current_runtime/source --output NEW_F64_PARENT

Both directions verify complete function bodies, aggregate order, every byte outside functions, all unit declarations, the dependency DAG and the original limits. The final placement is explicit; no search runs in this entry.

## Actual cold-build evidence and limits

Two independent cold builds each executed 36 compilers and one linker. All 40 complete products were byte-identical across distinct physical files. Both actual ELF relocation censuses were 32,768. The image is 14,716,928 bytes / ae3dfecd99e2b51eb1ddfc880e4137817efdaf588c5b7a29ff93af416cfa88c7. Complete original source, cold-build and cross-build reports are under receipts. Compressed carriers include their exact decoded pins.

The initial aggregate inverse-guard failure and the subsequent real two-unit cycle failure remain in the available tool-object snapshot. The successful source used 27 whole-function moves to repair that cycle and capacity. The snapshot preserves received SDK objects and content strings; it is not a reconstruction of original transport wire or missing historical records.

The first package staging attempt stopped on a missing old-parent builder before writing any payload. It remains preserved. The parent was restored to a new namespace from the complete sealed inverse and the same pinned helpers; all 39 complete files were verified. The parent-restoration receipt and available failed-stage tool objects are retained. No vanished historical path was refilled.

This entry performs source reconstruction only. It transfers no earlier numerical qualification and changes no default runtime or frontend. New joint-image numerical runs use the separately pinned a821 13-module client and the original frozen populations and comparers. All 17 full rewrite gates remain HOLD. External-call headroom is zero.
