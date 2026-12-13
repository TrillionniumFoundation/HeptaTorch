# Public wide-float data aliases

This inactive source increment enables ordinary opcode55 `.data` aliases for F64, F16 and BF16 on the exact 1,445-function parent. It changes one branch in the complete `data_alias` body. Private dtype3 remains rejected; the unchanged public/valid routes continue to reject rank greater than4.

The existing implementation already constructs a fresh Tensor through `detach`, retains the shared Storage, and replaces the temporary shared Version with a new Version whose counter is0. No data copy, allocator, release routine, field layout, dispatcher or opcode is added. The three floating dtype calculations are deliberately left in the body so the full edit is one branch operand and the complete old body is exactly recoverable.

The old image actually returned status7 for the three data-alias requests. `legacy-refusals.json` identifies the complete original records within both fully preserved reports. Those old results remain unchanged. The recent detach successes belong to the old a888/d346 image; they are not execution evidence for this candidate.

## Source identity

- Parent: 4,707,552 bytes, SHA256 `a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08`; actual Git blob `bd1aa5fbdcac39b7d9613f2d5bd683bdf84af825`.
- Candidate: 4,707,552 bytes, SHA256 `73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278`; actual Git blob `ccaaf3fc1077c27e5f3efc4a2b3b318a9b998c09`.
- Exactly one changed function, `data_alias`; all other1,444 complete function bodies and their order are unchanged.

`project.py` checks the complete parent and local contract, performs the declared body substitution, verifies the complete candidate identity, restores the entire parent, and compares every complete function. Its CLI requires an explicit contract SHA256 and creates new output files only. It executes no HIA, compiler, Tensor or Torch request.

## Remaining qualification

The implementation is not active in the default runtime and has no new native qualification. A new fixed-wheel three-dtype `.data` reference, candidate SOURCE/parser/SSA/partition gates, fresh build, raw Owner/Version/lifetime observations and exact native requests remain pending. `validation-plan.json` records this boundary; it is not an executable request or a passed result. The original Half47 and F6448 full-suite failures are retained, and no unchanged child is counted as newly executed.
