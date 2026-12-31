# Relational proof obligations

## Fixed source and control flow

Both complete programs and their exact two-function inverse are fixed before execution. The parser consumes every function, block and instruction line, validates local definitions and the types of parallel block arguments, and rejects unsupported syntax. Transfer arguments are read before the next block binds parameters. The original padding loop starts at 3 and increments exact singleton values until 8; its five reads are executed from the original source.

## Abstract values

A word carries inclusive u64 bounds and a canonical symbolic expression. A singleton is its exact decimal value. A non-singleton input retains its variable. Output admission requires equal expressions and bounds, plus equal ordered read operands. Equal or overlapping intervals alone cannot admit results.

For less-than, a.hi < b.lo proves true and a.lo >= b.hi proves false. Equality is true for equal canonical expressions; disjoint intervals prove false; singleton values are exact. Other comparisons reduce to these definitions. Every unresolved comparison refuses execution and requests a partition split.

Boolean operations and branch/select conditions require exact values. Loop addition is evaluated only on singleton integers and masked to u64. OR evaluates constants, removes exact zero, or conservatively uses lower bound max(a.lo,b.lo) and upper bound 2^64-1. OR retains every operand bit, so this lower bound is sound. Canonical OR expressions use only associativity, commutativity, idempotence and zero identity.

## Exhaustiveness and effects

Each variable partition must be contiguous, disjoint, start at zero and end at 2^64-1. Cartesian volumes are summed with BigInt and must equal 2^256 or 2^512. Every box retains complete arguments, before/after paths, calls, ordered reads and results.

The eager complex helper is an unchanged complete body restricted to constants, equality comparisons, selects and return, all total and effect-free. Its broad effect annotation does not imply an actual effect.

The unchanged complete address adapter computes index*8 and rec+offset with u64 wrapping and calls getr. Both sides use this same boundary with equal buffer identity, full record position and every index in order. Actual successful values lie in the independent word-domain over-approximation. If a read traps, equal ordered operands and the unchanged adapter/getr imply equal preceding read prefixes and first traps. The complete argument/default/error suffix is also byte-identical.

This is a source relation. Compiled behavior, real Owner transactions, C++ frontend and formal aggregate resource gates remain separate. Source counts establish no machine-code savings or declaration qualification.
