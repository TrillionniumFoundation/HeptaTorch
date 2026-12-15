# Native Int32 triangular indices

This candidate adds dtype 7 (signed 32-bit integer, four bytes per element) for
tril_indices/triu_indices through opcode 60015 version 1. The existing Int64
opcode 60012 retains every original function body. The new output uses the
ordinary Tensor, Storage and Version records and existing public rank-N
metadata, read and release commands. Raw destination-word fill remains bounded
to 32 bits.

The four authored HIA functions count through the original closed-form bound,
construct the ordinary [2, pairs] tensor, fill coordinates with explicit 32-bit
counters, and publish through the original response convention. Counter updates
and signed comparisons follow the pinned CPU TensorFactories.cpp loop; merely
truncating an Int64 output would be wrong for multiple overflowing coordinates.

Nine explicit type and descriptor hooks have whole-function inverse records.
They add the width and noAD descriptor enumeration while preserving all old
Storage, geometry, Version and graph checks. The old generic typed constructor
and legacy rank<=4 arithmetic continue to reject this newly scoped dtype.
Five complete original functions are copied under private names: two constructors,
the original descriptor validator, and both layers of tensor publication.
Only their names and explicit internal calls change. The entire original
allocation, descriptor, storage, retained public-count and publication predicates
are preserved; the global legacy dtype7 refusal remains enabled.
All other inherited functions are retained byte for byte.

The complete successor has 2323 functions: exact2313 + four authored functions,
five scoped original constructor/publication functions, and one complete old
dispatcher alias.
The builder reconstructs the complete I64 ancestor and performs two cold builds,
checking every source, object, tool, linker request, process receipt and product.

This package currently defines source and cold construction. No native
differential success, general Int32 arithmetic, full dtype contract or complete
PyTorch rewrite is claimed. Actual reference, full physical Owner replay,
allocation recovery, coordinate-overflow and inherited-population gates are
required before finite acceptance. The ordinary type map remains 0:F32,
1:Bool, 2:I64, 3:private scalar, 4:F64, 5:F16, 6:BF16, with this scoped 7:I32
extension.

## Preserved runtime failure and publication repair

The complete numerical workflow 49599344331 failed on the first empty Int32
constructor with status7. Before that failure, the same2320 image passed all1368
original Int64 inputs, their complete physical replay, and the original actual
allocation-failure/recovery controls. Both fresh reference populations were
collected. The entire workflow remains failed and grants no Int32 acceptance.

The new constructor reached the unchanged public tensor publisher, which called
the global legacy validator; its retained-publication callee repeated that same
global check. That validator intentionally rejects dtype7 for legacy operations.
The current source retains that rejection and routes the new scoped constructor
through two complete scoped publication functions and the entire original
pre-hook validator. The retained-publication source includes the actual existing
public-count protocol, not its older800 predecessor.

All five private functions invert to complete functions in the fixed2313 source.
The published global functions remain unchanged, including retained-row and
previous-validator checks. Two new cold builds and a newly bound complete
numerical run are required for2323; the earlier2320 source/ELF pins are retained
in their historical reports. A source-preflight image/count check rejects stale
numerical-image bindings before compiler execution.
