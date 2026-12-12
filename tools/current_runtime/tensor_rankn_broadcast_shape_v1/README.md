# Checked rank-N HIA broadcast shape planning

`rankn_checked_broadcast_shape(ctx, left_rank, left_shape_base, right_rank, right_shape_base, output_shape_base)` returns the output rank plus one, or zero for refusal. It aligns dimensions from the right. Equal dimensions are retained; one expands to the other dimension, including zero. Missing leading dimensions behave as one. Two scalars return one and write no output words.

A complete compatibility pass precedes the output pass. Ranks above 64 or incompatible shapes return zero without memory writes. Successful calls write each output word exactly once and preserve both input arrays.

The caller validates complete live input arrays and a disjoint writable output buffer holding max(left_rank,right_rank) words. Inputs remain stable across both passes. Every pointer addition stays within those ranges. The helper accepts unsigned dimension words for arithmetic planning; the caller separately enforces public signed dimensions, logical element limits, allocation size and real Storage capacity. This does not validate Tensor handles, ownership, dtype promotion, Version, autograd or rollback.

Actual model job 1a26843b0a0-10ced-bac6 passed 119,182 cases: 27,757 successes and 91,425 refusals. All 20 actual HIA semantic mutations were detected. The unchanged original integer interpreter executed 992,642 getw and 179,805 putw calls. A memory-event observer checked that every input dimension had been read before the first output write, refusals made zero writes, and successes changed only the expected output words while retaining every input and guard word.

The independent arithmetic reference uses set compatibility for each dimension pair. Cases include all rank 0..4 shape pairs over 0, 1, 2, 3; ranks through 64; scalars and empty dimensions; unsigned extremes and invalid ranks. Unsigned arithmetic success does not imply acceptance by PyTorch or the native protocol.

The archive preserves all individual results and mutants, the original interpreter, complete frozen parent aggregate, prior linear and broadcast model controllers, prior packet controllers and all derivations. Each complete derivation is reversed to recover original controller bytes. The restore tool verifies original relative paths, bytes and modes. Native integration and fixed upstream reference qualification remain separate gates. Canonical 800 and full upstream closure counts remain unchanged.
