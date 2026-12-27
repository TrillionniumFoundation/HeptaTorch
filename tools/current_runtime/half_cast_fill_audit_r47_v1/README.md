# Half cast fill ownership audit

This HIA increment admits two strictly checked original graph shapes through the existing global dtype audits: tracked BF16/ComplexHalf ToCopy nodes and untracked ComplexHalf leaves. It preserves the original ownership, count, saved-state and extent checks. The fill implementation and no-grad fill selector are unchanged.

The two whole original audit functions, their exact replacements and the new helper are included. TRANSFORM.py checks every declared edit and reverses the complete aggregate runtime. The source delta is one function, nine blocks and 61 instructions. Placement into the existing scan11 unit requires the existing getw and normalization_cast_graph_r46_v1 ABI declarations; the combined source gate owns that integration.

The actual bounded Python model executes the original HIA helper bodies on both original Owner snapshots (cases 2827 and 2850). Its 48 controls include complete so_audit, the unchanged no-grad fill admission, all-byte fill/version comparison and malformed-state controls. The byte effects of the original error path are preserved. The three fixed address/read primitives are the only modeled primitives; 213 helper bodies execute. The snapshots are backward-0-before, after the failed fill, not immediate pre-fill captures.

Reproduce with a separately materialized exact 0fd88734 runtime and its pinned original builder:

    python3 -I -S -B REPLAY.py --runtime /path/to/runtime.hepta --builder /path/to/build.py --output /new/path/model-output

The portable replay checks every input and executes the exact original model controller with relocated bundled Owner/census fixtures under 180 seconds and 2 GiB. It compares all 48 full control traces and all helper pins to the recorded result. It does not execute the HIA assembler, linker, PyTorch or native image. Native cases 2827 and 2850 remain unqualified until the unchanged original populations pass on a freshly built candidate.
