# Native HIA bitmap quotient and remainder

This successor derives the complete 307,858-byte linker source `08378601db48ce557533578c89dbd879117124fa61bc4520aec690973c46049f` from the fixed lookup-hoisted source `10af6af6...`. It changes only f41. The other 43 complete functions, complete program header, public interface, workspace layout, read/write order, branch arguments and original deadlines remain identical. The six explicit text changes have a complete inverse.

The two original bitmap blocks use unsigned quotient and remainder by the literal eight. Each u64 value has a unique decomposition `x = 8*q + r`, with `0 <= r < 8`. Logical right shift by three returns q and a mask of seven returns r. The original divisor cannot be zero; the new shift count is below 64. All subsequent addresses and bitmap bits remain equal, including inputs that fail a later buffer access. This preserves the original bounds failures and does not make an unsafe bitmap access admissible.

The fixed [HIA native implementation](https://github.com/TrillionniumFoundation/Hepta/blob/f33d8da316de8fdf27b504371f1a5310997ff548/hepta/hia_program_native.py) selects unsigned division and logical right shift for u64. Its complete source SHA-256 is `84f0ac31384218c0e9f3f0adb41f5551ce3aa6cf84ebec3a5eb70416a021d81a`.

Actual source derivation and complete inversion pass. The independent block-effect interpreter reads both whole original/replacement blocks and compares all branch arguments, ordered memory accesses, byte changes and bounds failures for 14,560 finite instances across 455 unsigned inputs. It also checks all 65,536 low-u16 arithmetic values. Three changed-mask/shift/direction controls produce detected counterexamples. These finite checks support the stated arithmetic argument; they do not replace native execution.

The reports under `reports/linker_bitmap_strength_v1/source-v1/` preserve these actual source-only terminals. Native compilation, complete original-request comparisons and measured performance are separate gates; no performance gain or full PyTorch qualification is claimed by this source checkpoint.
