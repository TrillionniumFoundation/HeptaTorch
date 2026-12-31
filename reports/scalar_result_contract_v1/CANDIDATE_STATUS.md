# Pure Scalar result type candidate

This directory prepares a candidate for the existing frozen declaration
`result_type.Scalar_Scalar(Scalar scalar1, Scalar scalar2) -> ScalarType`
(zero-based declaration index 1298). It does not install a qualified profile.
The installed R53 and explicit current110 can_cast/promote_types profiles,
their selection defaults and their evidence remain unchanged.

## Implemented HIA behavior

`HIA_EXTENSIONS.hepta` adds 12 functions and opcodes 61102, 61103 and 61104
for Scalar/Scalar result type, the native C10 default-dtype setter and getter.
The eight argument tags distinguish double, int64, the uint64 constructor,
complex<double>, bool, SymFloat, SymInt and SymBool. The uint64 constructor
has two type classes at 2^63, giving nine type classes in total. Symbolic
payloads remain opaque and the candidate does not evaluate symbolic values.

The reduction is derived from the complete frozen Scalar constructors,
Scalar::type, update_result_type_state, result_type and promoteTypes source.
Floating arguments use the current native default dtype; complex arguments
use ComplexHalf for Half, ComplexDouble for Double and ComplexFloat otherwise.
Integer and boolean classes retain Long/UInt64/Bool as prescribed by their
constructors. Native promote_skip_undefined is distinct from the public
torch.promote_types wrapper: the native Undefined result for bit types is
preserved, while the public wrapper's exception behavior stays unchanged.

The C10 default setter accepts native dtype enum values 0 through 47. Its
wire representation preserves the original Float and Double encodings 0 and
4 and encodes other values with marker 0x53520000. This setter is explicitly
the C10 setter; Python set_default_dtype has additional validation and
storage-class behavior that still needs separate actual observation.

Format/version/padding errors use code 265; invalid scalar tags or payload
shape use 264; an invalid native default enum uses 263. Existing promotion
error families are retained. New error records contain the default dtype
and error code so the Owner checker can recompute the pure failed query.
Complete transaction and state-rollback acceptance remains a pending gate.

## Complete source preparation

PREPARE.py pins the original source110 PROFILE, all 110 declared inputs,
the unchanged builder and stack inspector. It adds the 12 definitions,
changes three complete original function bodies, and verifies that the
other 4,467 original function bodies are byte-identical. Every aggregate
and unit edit has a byte-exact inverse. The reply validator moves from its
full original unit to scan3920v1_24; no extra object or relaxed function
limit is introduced. The original 64-unit import graph and all 14 limits
are checked by the original builder.

Preparation copies only the 112 declared source/control inputs, rather than
an arbitrary input directory tree. Every candidate write is checked against
a 64 MiB final-byte budget, a 96 MiB cumulative-write budget and a 16 MiB
free-space reserve. These are preparation disk bounds, not a claim of
formal runtime cgroup admission.

## Evidence and outstanding gates

The original full cold diagnostic stopped at compiler process 26 with exit
2. Two real HIA compile errors were corrected: repeated SSA names and a
function-header/entry-block parameter mismatch. A later whole-unit compile
was observed to succeed, but its temporary source/object/receipt were lost
in an executor reset and are not delivered as frozen evidence.

Preparation v5 was observed to exit 247 with empty streams; the cause is
unknown. Preparation v6's terminal result was not collected before reset.
Neither attempt is counted as successful. The preserved failed reports and
the explicit lost-evidence record accompany this candidate.

The reference-location job read its bounded directory inventory completely.
All 58 pages of the 3,762,545-byte report were frozen and reassembled with
the original full SHA256. Both known old libtorch_cpu.so locations are
missing. A second read-only job verified and queried the entire fixed
20,878,272-byte metadata index; it found no exact requested environment
pins. Neither job imported Torch. The original install report still pins
11 exact wheel URLs and SHA256 values; recovery must retain these identities.

The inventory commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and wheel
build commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e remain different
identities. Nineteen relevant full source files have equal bytes at those
two refs; this is a file-specific relationship, not commit identity.

Qualification still requires a complete fresh 64-object build and link,
full ELF/machine binding, a physically admitted fixed reference environment,
actual complete Scalar/default/error observations, complete Owner and
rollback acceptance, and a source-owned verifier through the real profile
selector. The formal observation budget remains 1,500 seconds per child,
1,800 seconds outer, aggregate MemoryMax 4 GiB and nice 19. This checkpoint
sets runtime_qualified and full_pytorch_rewrite_complete to false.
