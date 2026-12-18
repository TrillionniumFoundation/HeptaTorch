# Complete 3485 source and FE evidence

The corrected eight-function source candidate is
`d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787`
(11,581,825 bytes, 3485 complete functions). Its independent four-child
validation completed with four real zero return codes. This is source-only
evidence. No compiler, native tensor, Torch, numerical or physical cold-build
qualification was performed or transferred.

## Preserved outcomes

| Complete subject | Actual result |
| --- | --- |
| Original `97bb8f85` source | Original FE gate rejected an extra original delegate in the GC path. |
| First `14634543` candidate | FE rejected the eager F64 geometry owner-row read. |
| Second `bc11d903` candidate | FE rejected eager Half GC validation. |
| Third `8d8deb74` candidate | FE passed; the original whole-function SSA checker subsequently rejected duplicate names in two functions. This source is not build eligible. |
| Corrected `d21a9277` candidate | All 3485 original static gates, generic source relations, original FE domain and rejection controls passed. |
| Separate final argument `8c029f6c` candidate | An independently bound complete FE reader passed the same original FE domain. Its source and separate report are retained. |

The fourth candidate changes only block-local names in the two affected new
block sets relative to the third candidate. Its full source inverse to the
original `97bb8f85` source still changes exactly eight functions and leaves all
3477 other function bodies and all outside bytes unchanged. The complete prior
source, failures, FE passes, source producer versions and alpha-renaming map are
retained without rewriting their original outcomes.

## Original gates and complete domains

The producer now executes the unchanged `original_static_gates` function from
the full pinned factory source and its four original checker files. All 3485
functions passed global SSA uniqueness, block arity, the dense source envelope,
call arity and the original acyclic call graph with its exact external
interface. The maximum highest SSA slot was 1504; the original limit remains
2047 and the block parameter limit remains 16.

The FE denominator remains all 99 selected functions: 97 aggregate functions
and two complete external rounding leaves. The 97 remain 88 unchanged bodies
and nine complete inverses or delegations. All original `requires_grad=0`
predicates, 84 descriptor words, eight Owner tables, three allocations, two
live tensors and one unpublished promotion retirement remain active.
The actual run completed all 380 cases with 524 leaves, zero unfinished
branches and zero discarded branches.

The generic relations retain full unsigned input partitions, original
high-rank and held continuations, and the whole readonly selected, plain,
F64 geometry and Half validation closures. The proof establishes necessary
eligibility conditions and preservation on complete valid objects. It does
not claim identical old trap behavior for arbitrary malformed memory.

Two positive controls and all 27 negative controls passed. The original 21
domain and inverse controls remain, and six additional controls require
rejection by the original global SSA, dense parser, call arity, call DAG,
17-block-parameter and exact 2048-SSA-slot boundaries.

## Separate final argument subject

The complete source
`8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f`
(11,582,508 bytes) differs from `d21a9277` only in `command_argument`.
A full-source inverse checked that fact. A separate FE producer changes only
the explicit source hash and byte count from the eight-function FE producer;
its complete nine-edit inverse to the original image16 FE producer also
passed. Its actual FE invocation returned zero with the same 380/524 result.
This separate report does not replace the eight-function source derivation
or claim any numerical result for the final subject.

## Restore every original file

`summary.json` is an index. The complete reports, source inputs, all candidate
sources, original checker dependencies, old and current producers, requests,
stdout, stderr, terminal records and diagnostic files are in the compressed
evidence. No report is represented only by selected lines or counts.

```sh
python3 -I -S -B reports/f64_factory3485_fe_domain_v1/unpack_evidence.py \
  --output /tmp/new-fe3485-complete-evidence
```

The output directory must be new. The reader checks every ordered base64
chunk, the whole compressed archive, the complete member inventory and every
member's full byte length and SHA-256, then reads each restored file back.
It executes no code from the evidence. The archive has also been restored
and checked locally before publication.

The unchanged original numerical gates and a new physical cold-build
admission remain required for any numerical or PyTorch completion claim.
