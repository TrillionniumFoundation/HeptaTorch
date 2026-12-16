# Intel L9 successor of the complete F64 sqrt51 gate

This gate reuses the complete fixed actual Torch observations from the
original 51 cases and 236,978 elements. It does not compute host expected
sqrt answers or collect a new population. The prior shared2475/AMD-profile
observation retains its 12 failing cases and 6,251 finite 1-ULP differences.

All 16 original producer files are retained in a lossless source basis.
The complete source inverse runs before native admission. Twelve files,
including native execution, pure replay, every numerical predicate, every
Owner observation, the literal population and actual collector, remain
byte-identical. Four files change only the explicit source/build identity,
the observed 48-unit/151-product census, the source-inverse check and the
location binding to the exact actually executed original collector.

The full source is pinned to
`e2002ecbe0bbfa316b3faa5a07f0575c8d74277474aa9452ce6dfed72385c660`;
the ELF is pinned to
`28c17552f610efd51bfc1c588b5e3d7309783f110d7a0f69dd0710ed65f82080`.
Both cold builds and all 302 products/98 native processes are fully read
before execution, after execution and during independent pure replay.

The numerical contract remains finite **0 ULP**, exact signed zero and
infinity, and the unchanged NaN classification/quiet-bit predicates with
payload/sign differences recorded separately. Numerical failure still
finishes the complete lifecycle and retains all evidence. A successful
pure replay of a numerical failure does not reclassify that failure.

The original report schemas are preserved; each result explicitly binds
the new source and ELF identities. All native and pure output directories
must be fresh and separate. The actual reference directory and its old
producer files must remain at their recorded paths for complete custody
and argument-vector checks.
