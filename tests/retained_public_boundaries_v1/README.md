# Retained-gradient public boundary baseline

This fixed source first runs on exact image 2504 with retained opcode 60018 and
layout opcode 60017. It establishes the public error contract before the new
unified 60024/60021 adaptation. The shared source originals remain unchanged.
No result is transferred to an unexecuted image.

The gate reuses all twelve original retained-gradient lifecycle controls and
their exact physical/logical/Version, old-gradient, reference-count, private
intermediate, and complete reclamation predicates. The original native and
pure classes share one protocol module. The complete controls source inverse
permits only dependency routing and the two declared opcode constants.

Four additional fixed fixtures come from the same original actual Torch1908
population: ranks 5 and 64, transpose and positive-overlap intermediate views,
with and without the existing detached alias fill that changes shared Version.
Each performs all four original actual-gradient comparisons. After the first
backward, each executes 37 declared invalid public requests, each alone and
after a prefix that clears two live gradients. Every rejection must preserve
the entire Owner pointer/length/bytes and return no partial replies. Three
successful query frames must preserve all Owner bytes. All graph and gradient
objects must be reclaimed normally at completion.

The malformed requests exercise format checks, invalid and stale public handles,
backward target/seed admission, and a geometry reference outside the packet
payload. No internal row or Version memory is modified. These public controls
do not claim to cover an internally inconsistent stored row or stored Version;
that requires a separately established legitimate diagnostic interface.

Run with the regular isolated Python interpreter, without importing Torch:

```
python3 -I -S -B run.py --mode native --output NEW_NATIVE_DIRECTORY
python3 -I -S -B run.py --mode replay --native ORIGINAL_NATIVE_DIRECTORY --output NEW_PURE_DIRECTORY
```

Both modes run the complete fixed source/build reader in fresh subprocesses
before and after the controls, preserving all native products and all bound
inputs. The actual1908 reference is fully reread. Replay processes every raw
frame and complete Owner, and reads every original native file before and after.
The preflight flag checks source/build/reference binding without starting HIA.
