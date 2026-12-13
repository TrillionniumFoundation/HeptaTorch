# Functional masked_scatter161 HIA revision after fixed48 observations

This independent revision changes exactly the fill and tensor functions in the earlier inactive caedcca6 candidate. All other 1,473 complete functions, including the dispatcher, remain byte-identical. The complete revision restores caedcca6, and its whole parent inverse restores the frozen 4,786,676-byte masked_select1467 source. The old HIA hypotheses, code, metadata, and unexecuted SOURCE/cold drafts remain preserved.

The public record remains [161, 1, 1, self_handle, mask_handle, source_handle, 0, 0], with the existing 32-byte opcode/status/result reply. The proposed domain remains CPU detached noAD, rank 0 through 64, public dtype codes 0/1/2/4/5/6, Bool mask, and equal self/source dtype. Result shape is broadcast(self, mask); source consumption follows its independent logical C order. Surplus source is ignored and shortage rejects. Fresh output Tensor/Storage/Version, canonical-C strides, exact byte extent, zero offset, shape and detached metadata remain checked including empty outputs.

## Actual semantic correction

The unchanged fixed-wheel job 1a26da76b16-10ced-1150a observed 48 cases: 40 successes and 8 operator RuntimeErrors. All 40 successful outputs had initial Version 0. All eight raw-Bool65 examples produced only 00/01 output bytes, including all-false masks preserving logically unselected self values. The earlier candidate would differ in Version on all 40 successes and in physical output bytes on cases 18, 20, 22, 24 and 25. These differences are retained; no original observations were changed or removed.

The fill now normalizes unselected Bool self bytes as well as selected Bool source bytes; non-Bool words retain their original bits. The tensor path retains the allocator's already validated Version 0 instead of bumping it. Source count, source order, both broadcast checks, all allocations, full output validation, recaching after allocations, and exact scratch release are unchanged. Failure cleanup still relies on the unchanged public step's complete Owner trial rollback; this revision does not establish direct-helper failure cleanup or any internal allocation-failure point.

## Evidence and limits

A separate integer/byte checker compared all fixed48 observations, all 17 metadata fields, all three complete inputs, fresh output relationships, output/alias mutation and interleaved release, and 120 empty-alias input Version witnesses. It is not HIA or native execution. The three input aliases may share Tensor, Storage or Version; result identities are distinct from all of them in every observed success.

The fixed48 is a bounded characterization, not the final qualification matrix. In particular, raw Bool with inner-contiguous and outer-gapped geometry such as shape [2,65], strides [70,1], is not represented in these 48 cases. The wider matrix must cover that branch; no domain exclusion or success is inferred. No formal SOURCE, compiler, native, resource, derivative, full-schema or default-runtime qualification has run for this revision.
