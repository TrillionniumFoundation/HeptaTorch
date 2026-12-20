# main3908 native F32 division: SOURCE component

This component adds `Tensor.div`, `Tensor.__truediv__` and `Runtime._div` to the complete Sub production parent `abbf621eb5a8d0fa10e1902fbfc290340e93a879`. Three unique candidate files are stored under this report directory. They are not installed into the frontend by this package. The original 75 Tensor/Runtime method bodies, 56 Autograd cases, eight baseline cases, warning policy, getw guards, native source, Owner and Session behavior are preserved.

## Exact native route

Public request 2, operation 4 reaches the existing F32 binary implementation and creates graph kind 4. Full implementation bodies, typed headers, original module offsets and whole-module identities are included in the 211-body source cut. Declaration-only lines are not accepted as implementations. The supplemental eight-body selector review establishes why F32 rank 0 through 4 takes the original legacy backward route rather than the half or high-rank suffix paths.

The left gradient uses `divf(g, right)`. The right gradient follows the original sequence `left / right`, then division by `right`, multiplication by the incoming gradient, and final negation. The implementation and fixtures retain that rounding order. The public Python methods only perform existing admission, request, adoption and metadata operations.

Graph kind 4 saves the numerator when the denominator requires gradients, and saves the denominator when either input requires gradients. Original Saved node, Storage and Version references remain in charge of that lifetime. One new fixture releases the public denominator and forgets the intermediate before backward through a surviving sum. This is a source-defined test, not an observed lifetime result.

## Fixture scope

Eight new finite F32 cases add 125 actions, 66 captures, 25 gradient accesses, 13 same-gradient checks, nine backward actions, one native refusal and six host refusals. The complete fixture has 64 cases, 859 actions and 468 captures, including the original two lifetime captures. Its 163 gradient accesses and 67 same-gradient checks remain explicit.

The cases cover scalar division, both zero signs and mixed upstream signs, rank-two and rank-three broadcast, subnormal nearest-even rounding, rank-four extremes, empty shapes, shared-input cancellation, repeated retained backward, clear/held-gradient generations, shape refusal and Saved lifetime. Whole raw fixture text preserves negative zero; actual values must never be normalized.

The source analysis additionally records 22 terminal-word examples of the original divf NaN/infinity/zero branches. Actual nonfinite backward and Torch word equivalence have not been established. There are no NaN or Infinity values in the new fixture JSON. No retain-grad or matmul operand scope is added.

## Reproduction

The main entry is `replayMain3908DivisionComponent(packet, readBlobRawString, onEvent)`. Its packet, program and whole expected output are fixed in Ready. The read callback takes a Git blob SHA and returns the complete original text. It validates bytes, SHA-256 and Git identity. All concurrent read and check slots are reserved before awaiting completion. Generated results are synchronously captured before comparison.

The selector appendix has its own small fixed replay. Its callback takes a pin object; adapt an existing raw reader with `pin => readBlobRawString(pin.blob_sha)`. Its whole result is compared after capture. This distinction is explicit in Ready.

The original main replay freshly read 42 remote sources totaling 10,624,026 bytes and reproduced all four complete outputs. Its 156 checks accompany 69 composition, 2,434 source-cut, 848 fixture and 257 consumer-component source checks. A separate controlled reverse-completion replay reversed all seven concurrent batches and reproduced the identical 27,837-byte result. The selector replay freshly read 18 complete source inputs and reproduced its 128-check result, with 63 replay checks.

## Preserved failures and limits

The first source reviewer used an incorrect expected helper set for valid_f32. Its full error, source and one-edit inverse are retained. A later selector reviewer confused the 3,908 core-function count with the 3,936 total native definitions, which include 18 RNG and 10 Owner definitions. That original error, complete source and exact correction are also retained. These were author reader failures; the three candidates and HIA were unchanged by the corrections.

No Python, native program, Torch reference, actual archive or log was executed/read for this component. No ref was changed and no workflow was triggered. Native source still has 64 units and 32,732 external calls under the original strict 32,768 bound. Full observer/reader/contracts/workflow integration and real CI remain required before runtime qualification. Independent peer review is pending.
