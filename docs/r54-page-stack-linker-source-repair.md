# HIA linker: reserve the proved stack rounded to pages

The original 24 MiB resource test exposed a startup allocation error in the Image16 HIA session linker. The image embeds a verified stack requirement but still reserves the full 8 MiB maximum. On the current 16,773,120-byte image this fixed reservation, communication mapping and guard pages total 27,271,168 bytes, so startup exits 4 before returning a frame.

## Source change

The 307,129-byte original HIA linker (`cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c`) is transformed into a 309,879-byte candidate. Only two complete functions change:

- `f6`, the ELF/startup header emitter, reads the already validated longest stack path, adds the original 4,096-byte reserve, rounds the requirement up to 4,096-byte pages, and writes the actual mapping length, cleanup length, protected usable size and stack-top offset.
- `f0` checks the emitter's refusal result and propagates it through the original unsigned32 linker error result.

All 42 other function bodies, all 44 ABI headers, function order, export header, object/ABI/DAG/machine-call admission and the original longest-path computation remain byte-identical. Both complete forward and reverse source edits are included and independently replayed by root. The candidate is HIA source compiled through the fixed toolchain; the existing native image is not patched.

The pre-addition path bound is 8,384,512 bytes. Adding the 4,096-byte reserve therefore remains within the original 8,388,608-byte maximum. Rounding is checked to cover the exact requirement and stay at or below the same maximum. Both 4,096-byte guard pages, 16-byte alignment, startup error paths and matching unmap length remain. The original exact required-stack field is preserved separately from rounded allocation size.

| Current endpoint quantity | Bytes |
| --- | ---: |
| Longest simultaneous call path | 464,224 |
| Original reserve | 4,096 |
| Exact stack requirement | 468,320 |
| Page-rounded usable stack | 471,040 |
| Mapping including two guards | 479,232 |
| Image plus communication plus stack mappings | 19,353,600 |
| Unchanged resource-test address-space limit | 25,165,824 |

## Completed local validation

The complete typed SSA, CFG, ABI and call checks passed for all 44 original and all 44 candidate functions. Executing the complete original header-emission function in the independent checker reproduces every byte of the actual original 4,096-byte ELF/startup prefix. Eight complete header cases, 6,142 page-boundary layouts, six range/overflow refusals, five caller error/success paths, and twelve concrete source mutations are retained in the full 716,171-byte check record. Only the four declared immediate fields differ in the successful current header; the machine-budget value and every other byte remain unchanged.

The full 292,156-byte fixed bootstrap capsule is present as an exact Base64 envelope. Its original admission checks all twelve archive members (3,390,774 bytes), including the complete 729,088-byte compiler and 421,888-byte bridge. Their identities remain `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` and `caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286`. These are explicit retained bootstrap inputs, not newly rebuilt compiler/bridge binaries.

## Next actual acceptance

All twenty-two source/preparation/evidence files are under `tools/current_runtime/r54_page_stack_linker_source_v1/`. They preserve the original full linker source, candidate, complete source inverse, local checker/result, bootstrap capsule and admission, and the actual resource failure originals. This checkpoint changes source and validates its model; it does not claim a new native linker or application has executed.

The next run must first rebuild the original linker and match `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`, then compile/link the candidate through the same tools. A separate original65-process application build and full machine/stack checks must precede rerunning the unchanged original numerical/resource populations. Full SOURCE and full PyTorch acceptance remain separate gates.
