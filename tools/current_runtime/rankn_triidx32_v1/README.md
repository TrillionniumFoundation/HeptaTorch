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
Two complete original constructors are copied under private names for the new
factory; their only changes are the names and one explicit internal call.
All other inherited functions are retained byte for byte.

The complete successor has 2320 functions: exact2313 + four authored functions,
two scoped original constructors, and one complete old dispatcher alias.
The builder reconstructs the complete I64 ancestor and performs two cold builds,
checking every source, object, tool, linker request, process receipt and product.

This package currently defines source and cold construction. No native
differential success, general Int32 arithmetic, full dtype contract or complete
PyTorch rewrite is claimed. Actual reference, full physical Owner replay,
allocation recovery, coordinate-overflow and inherited-population gates are
required before finite acceptance. The ordinary type map remains 0:F32,
1:Bool, 2:I64, 3:private scalar, 4:F64, 5:F16, 6:BF16, with this scoped 7:I32
extension.
