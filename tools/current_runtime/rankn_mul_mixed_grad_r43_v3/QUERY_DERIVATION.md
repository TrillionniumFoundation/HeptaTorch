# Rank-N native grad_fn query delta

This package records two exact edits to `publicinspect_typed_body_v1` on the V30 source (`372fbff2a251633be2d34751c8011e9485ceb75e794ef503aeae8060a4337751`). The complete before/after bodies and `PATCH.json` are the source authority. Runtime qualification belongs to the composed V31 image and its separately recorded populations.

## Admitted metadata

The rank bound changes from four to sixty-four. The descriptor rank is an unsigned word; dtype admission remains F32 (0) or F64 (4). All lookup, handle generation, no-grad-view, and owner checks outside these two edits retain their complete original bytes.

Let `b` be descriptor birth (offset 320), `e` the stored epoch (632), and `c` the session clock (120). The unchanged metadata guard requires `0 < b <= c` and either `e = 0` or `b < e <= c`. Its effective epoch is `b` for the first case and `e` for the second. A stored nonzero epoch equal to birth remains invalid. The edit does not relax this distinction.

## Node classification

The existing classifier recognizes native kinds 10, 17, 44 and 48. F64 kind 44 additionally uses construction provenance 111 (as_strided), 112 (transpose) or 113 (permute); an already rebased kind-44 view reports the existing class 3 and provenance 144.

The added final selection recognizes kind 3 only when effective epoch equals birth. It emits class 5 (`MulBackward0`) and provenance 3. Because kind 3 is disjoint from 10, 17, 44 and 48, every previously accepted classification is unchanged. On valid metadata, effective epoch equals birth exactly when the stored epoch was zero, so a rebased multiplication is not admitted by this new branch. Unsupported kinds retain the original rejection path.

The old public decoder recognizes only classes 1 through 4. Class 5 therefore requires its own versioned decoder extension and explicit unknown-class rejection checks; it must not be interpreted through a fallback class.

## Wire, ownership and resources

The response still consists of the original 32-byte header plus six little-endian words: ABI version 1, internal node, birth, effective epoch, kind and provenance. The complete writer and its 80-byte remaining-capacity guard are unchanged. Empty-node results retain value zero and an empty payload.

These edits add seven instructions and no external calls or blocks. The function signature and all existing ownership operations are unchanged. Node queries may use the pre-existing lazy view-history refresh; this delta does not make that internal refresh state-free. Consequently the mutable and read-only view validators must agree with the states that an accepted query can publish.

## Composition obligations and retained failures

The query delta alone does not initialize missing constructor provenance, repair retained-gradient hook attachment, or qualify refreshed view epochs. Actual V31 v2 owner snapshots found a tracked rank-five F64 kind-44 view with construction provenance zero; V31 v3 separately changes the successful tracked constructor and its matching validators. Unknown fresh F64 kind-44 provenance remains rejected here.

The original V31 v3 mixed-tracking population passed all sixteen cases. Separate retained-gradient and F32 rank-five rebase observations still exposed mismatches, including a successful query publishing epoch/snapshot fields that an old validator treated as reserved zero. Their original results and raw owner snapshots remain evidence for the next composed repair; they are not reclassified as successes by this source derivation.
