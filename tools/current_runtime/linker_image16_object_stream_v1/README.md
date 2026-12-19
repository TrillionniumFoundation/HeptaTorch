# Bounded object-streamed image16 linker candidate

This isolated source layer changes only the fixed image16 link entry (f0) and relocation enumerator (f4). The other 42 complete HIA functions, including the entire relocation validator f5, are byte-identical. The fixed parent is 307,129 bytes / cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c. The candidate is 310,378 bytes / d3f1fb0d584b07e3a4406082268e04597a4a83aa914743c57858ef282896924b.

The candidate has not been compiled or executed. Its qualification is HOLD. The original image16 profile, locks, global relocation limit, failed runs and source-prediction results remain unchanged.

## Actual fixed constraints

The old linker records every nonzero relocation in a workspace table at [1,572,864, 2,359,296), using 24 bytes per row. Its counter is the u64 at workspace offset 32. The complete f5 rejects the next row when the count is already 32,768; a whole input with exactly 32,768 recorded rows is allowed by this particular check. The existing planner is deliberately stricter: predicted external calls must be less than 32,768.

The module-DAG requirement is also an actual linker condition. f25 calls f23 to build a dependency matrix from every declared import and then calls f24's readiness elimination. f34 separately uses provider-first order to derive stack costs. An acyclic whole-function graph does not make a cyclic module graph acceptable to these unchanged gates.

The current linker accepts canonical ET_REL modules and emits an ET_EXEC image with no section table. Its final output cannot be fed back as a canonical module. A partial ET_REL writer would additionally need exact nine-section layout, interface and stack metadata, remapped symbols/relocations, checked private helper tails, actual machine-call correspondence, and a still-acyclic quotient module graph. That is a substantially larger implementation than this two-function candidate.

## New capacity contract

The new profile retains the original 64-object, 32 MiB request, 16 MiB image and 32 MiB workspace bounds. The original patch table remains exactly 32,768 rows / 768 KiB. It is reused for one original object at a time. The original f5 capacity check remains byte-for-byte and now applies to each reused object table.

A checked total count is stored at workspace offset 112. The first-pass encoded total is stored at offset 120. Both previously unused header fields lie outside the stable object/section/symbol/global metadata. The total is explicitly bounded by floor(actual request byte length / 24); at the unchanged maximum request this is 1,398,101 rows. The success result is total + 1 and zero means rejection. This is a different capacity contract in a new profile, not a numeric edit of the old global-limit profile.

The unchanged caller-side compiler/object/source/stack budgets still apply. Actual object size and native compiler/linker acceptance are not established by this source review.

## Two complete passes

Pass 0 runs after all original object, symbol, interface, module graph, machine-call, stack and public-entry checks. It visits the original object, section and relocation rows in the original order. Each object starts with the local table count at zero. The global byte-overlap bitmap is cleared once before the entire pass and remains live across every object. Thus reusing the patch table does not discard overlap checks between objects.

Pass 0 cannot reach an output writer. Only after the complete pass succeeds does f0 clear/output the original ELF headers and copy all original allocated section bytes. These operations write only the output buffer.

Pass 1 clears the same global bitmap once and repeats the same f4 traversal over the same immutable source. For each object it reruns the unchanged f5, drains that object's bounded table to output, and proceeds to the next object. f0 requires both complete encoded counts to match before returning the image size.

The source proof binds the complete old and new function bodies, every instruction, all call and CFG arguments, and the original buffer origins. Phase is used only for the 0/1 check and to select output draining. All original row-indexing and relocation-guard blocks retain their complete text after stripping the explicit output/phase carriers.

## Conditional memory argument

The original f5 writes only its count at [32, 40), its bounded patch rows, and the overlap bitmap at [16 MiB, 32 MiB). Its complete metadata-lookup closure is read-only. The new f4 adds only the count at [112, 120); f0 saves the first-pass count at [120, 128). These are disjoint from object, section, symbol and global records.

Under the original HIA contract of an immutable source and disjoint output/work buffers, both passes therefore see identical lookup metadata and the same bitmap history for each source row. The applying drain reads patch records and writes only output. A normal successful validation pass makes the second pass's validation branches repeat success. The additional complete-count comparison guards the public success return.

This is a source-grounded argument, not an executed linker result. It does not claim output rollback after a trap or after an external violation of the original immutable/disjoint borrow contract.

## Source verification and prior reviewer failures

The final source review executed 6,676 checks. It covers all 44 definitions, 1,030 blocks, 4,849 assignments, 770 call sites, all opcode/operand types, CFG arguments, unique SSA names and full two-function inverses. Maximum function blocks are 103, maximum SSA slot is 1,247, and the largest block parameter list is 16. These remain within the original compiler profile.

Two review-only issues are preserved: the old aggregate parser rejects the linker's legitimate exports(f0), so the dedicated module parser verifies the exact original header/export plus all function bytes; and the first source reviewer incorrectly tried to strip old carrier placement from the newly replaced b6 control flow. Only the reviewer was corrected. The candidate HIA did not change.

The earlier 389-check fixed architecture report also preserves its initial reviewer failure concerning a source manifest's self-identity. That correction did not alter compiler/linker sources.

The full fixed final linker HIA is present in the source input capsule. The compiler's original generator and all fixed adapters are complete and identity-bound, but the generated final 490,766-byte compiler HIA was not independently received in this investigation. Its pinned expected identity is recorded without claiming a fresh full-byte read.

## Composition interface

Run the standard-library-only source composer with the exact already-derived image16 parent:

    python3 -I -S -B compose.py --parent /absolute/fixed-image16.hepta --output /absolute/new-streamed.hepta --report /absolute/source-report.json

The composer requires the complete parent and candidate pins, all 44 definitions, exact f0/f4 changes, all 42 unchanged bodies and whole global/coordinate inverses. It creates output files exclusively. No native process, linker invocation or Torch execution is performed by this command. Python execution of this composer has not yet occurred here.

## Required next gates

1. Compile the new candidate with the exact fixed compiler and all original resource limits; bind a new linker native identity and startup/packer custody.
2. On the original supported small population, link with both old and new tools and compare the entire ELF bytes, relocation counts, ABI/stack receipts and process outcomes.
3. On the intended complete main3727 population, receive actual per-object and total ELF relocation counts, exact source/object identities, unchanged module-DAG and stack results, and same-budget cold-build receipts.
4. Execute the intended applications against that exact new image and separately qualify the fixed Torch reference.

No existing source PASS, old cold-build success, grouping prediction or prior application qualification supplies these missing native gates.
