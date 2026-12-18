# Conditional family source coverage for sub3398

`family_source.verify(repository, build_directory, bind)` verifies the complete
sub3398 runtime and Owner sources and independently recomputes the actual entry
ABI from the selected complete source/object/native inputs. This namespace is
separate from the a38 coverage modules.

The fixed source is 11,133,259 bytes with SHA256
`4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc`.
The fixed native is 12,541,952 bytes with SHA256
`49e451ca168e5ef12661eafbf95735f7925fb349ca7d13b77fb0bf6150e0a0f6`.
The unchanged complete Owner source is 21,232 bytes with SHA256
`deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67`.

## Complete source delta

The independent measurement reconstructs every new source byte from the full
a38 parent and the five complete function inverses. It restores every parent
byte in the reverse direction. Exactly four existing functions change and one
helper, `f64subad_negate_seed`, is appended; 3,393 parent function bodies remain
identical.

The original fixed a38 census executes unchanged. A separate measurement of the
old source must equal its entire result before the same measurement is applied
to the new complete source. Measured new counts are 3,398 functions, 3,185
reachable functions and 2,818 functions carrying a state alias. The only alias
delta is parameter 0 of the new helper. Every old alias context, all 24 primitive
state writes, the three literal family-write sites, the 1,201 unresolved
nonconstant `putw` addresses, and the external-helper state-alias inventory are
identical. The complete instruction-operation domain is also unchanged.

`complete-source-alias-delta.json.gz.b64` is the lossless full 1,922,867-byte
measurement, including both complete inventories and the whole 3,398-function
provenance. `source-alias-measurement.json` binds each encoding stage. Each
module inverse contains its entire predecessor source and every exact forward
and reverse edit. New census sizes come from the actual measurement.

## Explicit boundary

The success status is `PASS_ORIGINAL_RESOURCE_FAMILY_TRACE_SOURCE_COVERAGE`.
It covers the source and ABI prerequisites for a runtime trace. It does not
claim that a runtime trace has executed or that the subtraction candidate is
numerically qualified.

The complete global static indirect-address review remains
`BLOCKED_ORIGINAL_RESOURCE_FAMILY_INDIRECT_ADDRESS_PROOF`.
`no_intermediate_new_family_for_original_frames` stays `False`,
`clone_and_resize_preserve_family` stays `None`, and
`runtime_family_trace_required` stays `True`. Every actual retry entry must
independently show its complete initial family equals the captured preframe
Owner family. Complete hardware entry, eight-byte write, and return observations
are required for every actual frame. Endpoint equality is insufficient.

Initialization is proved for every normally completed initializer, including
unsigned wrap in its address expressions. Same-capacity clone copying and the
resize migration prefix are preserved facts; later indirect migration writes
remain subject to the actual-entry requirement. State allocation, resize,
destruction and pointer construction do not occur inside the aggregate entry
closure. External helpers receive no state alias. The actual single Owner entry
call passes the allocated trial as its third 16-byte argument slot.

No default runtime, original regression qualification, or full PyTorch rewrite
claim is promoted by this package.
