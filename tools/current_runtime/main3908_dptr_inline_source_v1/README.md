# Exact3908 dptr inlining source

This independent source profile lowers 1,061 calls to the complete original single-block dptr implementation in 642 existing functions. It retains all 3,908 original function definitions and every public ABI. There are still 62 core objects, the unchanged RNG object and the unchanged 26,483-byte Owner object.

## Source and capacity

The frozen parent is publication 3d0a00ea6dab5a34c67dcb9399724001f7681098, namespace tools/current_runtime/main3884_call_forwarders_source_v1, with complete source 12,839,315 bytes / b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165.

The candidate is 13,712,857 bytes / 75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38. The complete scoped source still contains 43,583 call instructions. Predicted external call sites decrease from 32,732 to 31,671. The original strict gate remains external_calls < 32768; the candidate has 1,096 usable sites below that threshold. These are source counts, not received ELF relocation rows.

Each selected call is replaced by all eleven original dptr instructions, in their original order. Only formal-to-actual names and fresh SSA temporaries change. Its getw call uses the already-existing, byte-identical unit-local getw forwarder. The original dptr, getw and all 24 forwarders remain complete and unchanged. No new functions, private core definitions, duplicate definitions or objects are added. Original input buffers, numerical operations, tensor operations, ownership and error protocols are unchanged.

The original two-call path caller -> dptr -> getw becomes caller inline instructions -> existing forwarder -> getw. Live ranges and stack frames can change. This source result makes no CPU, stack-size or speedup claim. Fresh compiler/linker execution, the unchanged ELF and stack checks, and the original 48-by-2 same-image behavior suite are required before promotion. Original current3908 image/catalog qualification does not transfer.

## Exact composition and packing

The complete model binds every original body, all 1,061 complete before/after call blocks and SSA substitutions, original and candidate source offsets, and both full literal and coordinate inverses. All 3,266 unmodified bodies remain byte-identical. The entire original source SHA is recovered by each inverse. Full source/ABI/CFG/SSA/call-DAG checks cover all 3,936 scoped definitions, including the 18 RNG and 10 Owner definitions.

Twenty-three complete core units change; the other 41 whole units are unchanged. Every group retains its original membership. The new dependency traversal exchanges exactly two whole definitions and their export-list positions in unit26. The complete packing correction retains both full unit before/after images and an exact inverse. This keeps the existing partition ordering predicate unchanged. All 65-function, 3,600-instruction and 1,000-block packing limits, 256-signature and 64-object limits, the original SSA checker, and every original builder limit remain in force.

The source was constructed with bounded 3,000,000-byte aggregate buffers. An original metadata-order reader failure and a final Git index readback failure are preserved in the evidence package. The former was limited to comparing canonical import-map order; the latter was recovered by rebuilding the exact index from already frozen whole outputs. Neither was a native execution result.

## Independent CPython producer

Run with the fixed original parent checkout available:

python3.12 -I -S -B tools/current_runtime/main3908_dptr_inline_source_v1/prepare.py --producer-root "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3908-dptr-inline-source-preflight/prepared"

The wrapper verifies all 207 complete parent/ancestor inputs, invokes the unchanged current3908 producer in the same process and restores argv. That producer retains the older3884 40,265-call refusal and current3908 32,732-call accepted source prediction in its complete reports.

The new composer reconstructs the exact candidate from the complete parent body images and the original dptr body. It independently verifies all call substitutions, both whole inverses, original ABIs, full normalized facts, structural checks, SSA slots and scoped call DAG. The unchanged partition function emits the exact frozen64 units, and the unchanged builder repeats complete check-only admission. All complete reports, source parts and failures are retained. Source preparation executes no compiler, linker, HIA VM, native image or Torch.

The independent preflight workflow is .github/workflows/hia-main3908-dptr-inline-source-preflight.yml. This package does not modify the published current3908 profile, any old reports, the default current800 entry, application fixtures or reference comparison predicates.

Qualification: HOLD until complete new actual source, native, ELF/stack and original48x2 receipts are received.
