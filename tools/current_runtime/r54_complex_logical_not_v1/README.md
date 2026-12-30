# Complex logical_not HIA candidate

This candidate addresses the 18 actual complex64/complex128 status 7 failures in the original 112-case public API run. The original report remains complete and unchanged. Its actual result is 94 passing and 18 failing, not a passing native result for this candidate.

## Source change

The actual f7ec110 parent is fixed by its complete SOURCE_INDEX and every local member. Current client dtype declarations bind complex64 to 7 and complex128 to 8. Only rankn_logical_not_common_tensor, rankn_logical_not_fill and rankn_logical_not_value change; their runtime, unit 08 and manifest are the only three changed files. All 107 other members and 4467 other functions remain exact.

The common function admits the two complex dtypes through its local unary gate. Its entire geometry, Bool allocation, output validation, Owner and failure suffix remains byte-identical. The fill function retains both original scalar load sites: complex64 reads its packed 8-byte word, while complex128 reads adjacent real/imaginary 8-byte words. Shared typed_load still rejects 16-byte requests with status 7. The scalar result checks both IEEE magnitudes for zero, ignoring each sign bit; either nonzero component, NaN or infinity produces false. Original integer guards/results and all other value fallback logic remain in place. No Python computation is added to production.

## Actual local validation

The original full 64-unit parser and all 14 source limits passed:4470 functions,44365 blocks,211367 instructions,26479 external calls; net +29 instructions/+2 blocks. ABI, ordered declarations and dependency DAG are unchanged. This establishes no compiled image size or machine/stack result.

The source VM executed 49 complete HIA bodies under named allocator/storage/Owner boundaries. It passed 968 admission combinations,9160 complex scalar combinations,70485 pre-existing scalar cases,40 complex layouts and 40 legacy layouts,27 error cases,180 original command cases and 19 semantic mutation rejections. A separately bound replay of all 112 actual API literal inputs reproduces the old 18 status 7 failures and obtains the original expected Bool bytes with the candidate. All 94 old passing inputs retain complete call arguments and byte-access traces. This replay is not native execution or a full Owner proof.

## Retained local failures

The first isolated draft used incorrect 3/7 dtype identities. Its full source patch and the real transposed-layout failure are preserved. No H process used it. The corrected generator validates the actual complete client enum 7/8. A later trap-fixture failure truncated storage metadata before reaching the intended data lane; its full failure, checker and exact fixture-only inverse are retained. The corrected fixture preserves metadata and observes the intended second-lane byte trap before any Bool store. No production predicate was weakened for either correction.

## Remaining real gates

Root must materialize this explicit source generation, execute a fresh original 65 build, validate complete 64 machine/stack and rerun the original 112 API population. The image cap remains 16 MiB and the original 8 MiB stack cap remains. The previous 58ad image has 4096 bytes spare; source instruction counts do not establish the new image size. The original 731/additional 244 numerical route remains separate, unchanged and unqualified for this new source. Precision's seven copy/autograd function changes have not been merged or given this candidate's local results.

The complete runtime gzip envelope plus full whole-body/file inverses permits deterministic recovery. All H execution and main publication remain with root.
