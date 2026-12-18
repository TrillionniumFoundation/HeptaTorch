# MSE leading-axis gradient correction

The prepared HIA source now restricts the MSE direct-gradient shortcut to a
parent with the same rank as the broadcast result, in addition to the existing
element-count and non-overlap predicates. Three HIA instructions read the parent
rank, compare it with the broadcast rank, and combine that result with the old
element-count condition. All other 3,618 function bodies remain byte-identical.

This corrects the mechanism behind the six retained strict differences:
[2,3] target gradients for an output shaped [1,2,3] must pass through the
existing zero-initialized accumulation. The old shortcut copied the first
negative-zero contribution directly and skipped the leading-axis reduction.

The original complete 122-file v4 source package and source proof remain
unchanged inside the new 133-file source package. The wrapper executes every
original source control and adds four rejection controls for the new predicate,
branch bypass, rank read ABI and duplicate definition. All previous source
inverses and the new whole-function/whole-source inverse are preserved.
Original 2,047 SSA slots and 16 block arguments remain the limits.

The independent mechanism review reads the complete original gradient buffer
initialization and contribution code, plus the fixed upstream sum-to source.
Its 6,821 positive-shape combinations include 388 leading-singleton cases.
That review is a source analysis and grants no numerical qualification.

The new source package is published for review while its fresh source execution
is in progress. The new native image, original 192-case strict comparison, and
same-parent63 native comparison still need their own successful observations.
The old six-difference failure remains in the repository. Full PyTorch
acceptance remains HOLD at 0 / 2,590 declarations, 0 / 688 derivatives and
0 / 17 subsystem gates.
