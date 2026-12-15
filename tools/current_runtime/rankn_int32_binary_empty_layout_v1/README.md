# Private Int32 empty-layout continuation over complete2378

This layer adds one HIA function,
`rankn_int32_binary_empty_permuted_strides`, and changes only
`rankn_int32_binary_permuted_strides` to dispatch zero-element results to it.
The complete2378 predecessor remains independently reproducible. The result
contains2379 functions and uses the existing150 protocol.

The new empty helper is the entire original3273-byte
`rankn_i64_empty_permuted_strides` with only its declaration, initial data
byte step8 to4, and signed magnitude divisor8 to4 specialized. Metadata words
remain8 bytes. Signed division uses the original unsigned magnitude,
quotient and two's-complement sign restoration. Empty byte products wrap at64
bits exactly as in the original helper.

The unchanged complete2954-byte `rankn_i64_empty_normalize_strides` repairs
negative element strides in reverse dimension order with the same positive
signed64 multiplication bound. It contains no storage dtype computation.

The new gateway has two whole independent inverses: the current4524-byte
I64 empty-aware gateway specialized for private32, and the preceding3994-byte
private Int32 strict gateway with only its initial empty dispatch extended.
Everything from `block reversed_scan` through the end of the previous
nonempty function remains byte-identical. All original I64/F32 helpers,
arithmetic, tensor/constructor/dispatcher bodies, allocation, publication,
release and Owner predicates remain unchanged.

## Entire parent identity

The only admitted parent is2378. The patch removes its three exact private
appended functions and reverses its one whole tensor-callee edit. The entire
source must restore SHA256
`6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd`,
the frozen2375 source. It reruns the complete fixed2378 constructor and
requires every output byte to equal the supplied parent. This is a complete
source identity proof with no wildcard parent or function-count substitute.
The successor reverses to every2378 byte, preserves all2377 unchanged parent
functions and passes complete SSA, ABI, dependency and call audits.

## Required actual evidence

The original2375 failure remains a failure. The new source addresses the
Int32 C empty byte-wrap boundary while retaining B's correct2^60 leading
stride. Source-derived layouts for the original A/B/C/D cases have leading
2^59,2^60,262144 and the zero-after-leading-zero pattern respectively. These
source facts are not native or Torch qualification.

The full twelve-stage populations, original2559/7677 pairs/actions for each
dtype, raw Owner replay,56 MiB allocation/recovery gates, fresh huge-empty
references and complete private/cold custody remain required. Historical
I64 empty-layout1396 source/raw evidence establishes its B/C success
contract; current-image tests must execute that whole contract against a
fresh actual oracle and retain the entire1394 parent-control source.

A separate full boundary population must exercise signed byte overflow,
normalization, reverse permutations, empty/nonempty outcomes and rank64.
The full binary contract remains HOLD pending required actual populations;
universal default-layout compatibility and full PyTorch are unqualified.
