# Complete F32 CELU qualification source

This package specifies a bounded native qualification. Its presence and source
checks do not grant numerical credit to any ELF. The candidate must be explicitly
sealed, admitted from two complete independent cold build receipts, and then pass
the actual producer and the independent pure reader.

The fixed input is every row from the original three CELU studies, in original
order: 1360 main rows, 128 scalar/empty rows and 112 reciprocal-boundary rows.
The 1600 rows contain 1224 complete successes, 336 forward parameter refusals,
and 40 successful forwards followed by a backward coefficient-conversion refusal.
The separate 12 rows retain all four SavedVersion-priority failures and eight
backward coefficient failures, including output-only mutation and empty tensors.
The 40 backward failures must never be moved to the forward phase.

The wire operation is (3, 65558, input, raw64_alpha), graph79. Alpha is transported
as the exact original u64 F64 word. In-place +1 uses the established opcode95 F32
word 0x3f800000. No float/NaN-payload normalization occurs in the wire encoder.
Forward and gradient comparisons require identical F32 words, including NaN sign,
payload and quiet bit, infinity sign and signed zero. Shape, strides, offsets,
storage length, requires_grad and versions are exact. There is no tolerance.

Every successful row runs two real seeded backward transactions and keeps the
first public leaf gradient alive across the second. The original direct-gradient
words are independently compared with the first leaf result. The native direct
contribution metadata is not separately observed by this public API; the report
states that limitation explicitly. Actual first and repeated leaf metadata and
the held public alias are checked. Outputs also expose the exact saved raw64 alpha.

Every refusal uses the actual forward or backward command and compares the entire
Owner dictionary and all Owner bytes before and after the failed packet. Input,
seed, output and gradient public poststates are checked. Every case releases its
actual unique handles, returns to the complete baseline Owner counts, and executes
the original whole Owner/Storage/Version/descriptor audit.

The producer captures 100 bounded matrix children and one priority child, their
complete requests, responses, control streams, EOF/exit records and every complete
physical Owner archive. Both cold builds and the complete native-to-original800
inverse are independently rechecked. The pinned original eleven Torch provenance
checks and all 12567 installed wheel members before and after remain mandatory.

The pure reader executes the identical gate against recorded streams for all1612
rows. It requires equality of every actual result and the entire numerical counter
dictionary; consumes every frame and Owner; recomputes both cold admissions and
the whole source inverse; and reads the complete wheel custody. An audit hook
forbids subprocess/native/Torch execution, resource limit changes and /proc access.

The original four reference scripts are copied byte for byte. A fresh original
observe() executes unchanged and must equal every field of the frozen observation
before the additional physical snapshots are accepted. reference_only.py permits
that full source-observer check without native execution. It is not a native PASS.

Use source_controls.py under isolated CPython3.12 -I -S -B with the exact input
contract SHA. seal_candidate.py binds the complete package to an explicitly pinned
source/project/contract/function count and records the full original800 inverse.
qualify.py requires the two actual build directories and receipt hashes, exact
qualifier/contract hashes, the original reference directory and one paired private
oracle lock. read_record.py requires the actual report and reader hashes. No tool
here launches a cold build or borrows qualification from another candidate.

The source basis is celu_f32 d15a2c2f878d01088e3ee7152734e788509390e361527797819d253526d91cfe
(1095 functions). It may later be bound to a combined source only when that actual
source's complete inverse captures this fixed CELU component. Original GELU
framework sources used for physical recording/custody are kept as complete
immutable snapshots with whole-file inverses; their numerical cases are not used
as CELU expected results. No allocation-pressure or additional dtype qualification
is claimed by this 1600+12 corpus.
