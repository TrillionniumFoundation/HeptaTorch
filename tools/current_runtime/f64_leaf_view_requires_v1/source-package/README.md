# Ordinary F64 leaf views

This isolated successor changes three complete existing functions and adds four private helpers. It accepts a genuine rank-0-through-4 F64 leaf view only when its base is a plain tensor without autograd history. It keeps the original complete geometry, gradient binding, public handle, base generation, Storage, Version and reference-count checks. The shared F64 autograd validator is unchanged.

The old leaf setter is preserved under a declaration-only alias. The new private validator is a complete clone of the old plain-F64 validator: five view metadata words are checked through the full existing view/base validator instead of being required to be zero. The audit and collector continue into their complete original paths after this narrow predicate; the incoming reference census is unchanged.

The intended regression is the frozen wide-F64 eight-case public 14-field matrix. Its original failure, Torch reference and expected values remain immutable. Source qualification, paired builds and actual public results are separate. This change does not qualify the paused original Owner/lifetime or 35-group gates.
