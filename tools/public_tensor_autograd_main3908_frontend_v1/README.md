# Native public Tensor division on current3908

This source adds Tensor.div(other), Tensor.__truediv__(other), and Runtime._div(left, right) to the same installed heptatorch Tensor API. Both operands must be live tensors in the same Runtime, with the already admitted F32 rank-0-through-rank-4 domain. The implementation sends the original public request (2, 4, left, right); it performs no Python arithmetic or gradient computation.

## Native behavior and ownership

The complete current HIA route reaches scalar_binary, divf, and the original packing implementation. Native bshape and bindex decide trailing-dimension broadcasting. Incompatible shapes retain the original status 2 refusal and complete Owner rollback. Empty tensors follow the original native loop bounds.

The backward route is the original kind-4 branch. The left gradient uses divf(g, right). The right gradient uses negf(mulf(g, divf(divf(left, right), right))). Both divisions and intermediate binary32 roundings remain in that order.

SavedStorage, Version, graph references, session finish, public release, gradient clear and canonical gradient publication rules are unchanged. Division results receive no new matmul-operand or retained-gradient eligibility. Metadata failure releases a newly created result through the original exception-preserving path.

Complete native division-by-zero, nonfinite and signed-zero branches are included as SOURCE evidence. New nonfinite runtime or Torch equivalence is not qualified. The finite cases compare actual raw binary32 bytes and zero signs without normalizing observations.

## Full fixture and consumer population

All 56 previous autograd cases and the separate original 8 baseline cases remain. Eight new division cases add 125 actions, 66 public captures, 25 explicit gradient accesses, six host boundaries and one native shape refusal. The whole autograd fixture has 64 cases, 859 actions, 468 captures including the original two lifetime captures, 163 explicit gradient accesses, 32 host boundaries and eight native refusals. Each of the two cold images must run this same full fixture and original reference predicates.

The repaired Sub refusal prefix is [5, 2, 5, 2, 2, 10, 2]; division appends the eighth status 2. The original six-status source defect and its four-file repair remain in the evidence. The repair is a source finding, not an observed native failure.

All 74 previous class methods remain whole and unchanged: Tensor 32, Runtime 41, NativeError 1. The three additions produce 77 class methods. The original top-level _decode and its local pairs function remain separately byte exact. Counting that one local function gives 75 inherited and 78 current indented definitions; pairs is not a NativeError method. The original text-scanner misclassification and its mandatory source-guard failure remain in the evidence, together with the seven-file AST census repair. Original numeric tolerances, raw-word comparisons, Owner checks, lifecycle observations, process limits and cleanup requirements remain.

## Source admission and actual status

div_source.py binds the complete extension, the current64-unit plan, 219 full HIA function bodies from39 original modules and the complete unchanged Owner source. It passes verified whole Sub before-images to the original Sub, Abs, Neg and historical guards. The326 forwarded getw sites and all11 original getw controls remain mandatory.

The strict reference stderr policy, warning category/text/count policy, three warning helpers and entire14,030-byte warning control source are unchanged. All163 explicit gradient actions still use that same reference reader and custody path.

The underlying current3908 source and ELF,64 cold objects,132 cold products,130 runtime children plus8 linker children, strict external-call ceiling and compiler/ELF/stack gates remain unchanged. The main workflow retains52 actual steps (46 inline and six bare sequence entries) and the shared warning workflow retains3; only source pin maps change.

Hosted source replay executes no Python, native Tensor or Torch, dispatches no workflow and writes no refs. Full runtime qualification requires actual gates and complete receipts.

For lexical accounting, the Sub fixture has65 numeric JSON -0.0 tokens and five further occurrences in descriptive strings. Div has90 numeric tokens and the same five string occurrences. Numeric additions therefore equal25. Earlier text-wide counts70 and95 describe the broader string scope; their original texts and the correction are retained.
