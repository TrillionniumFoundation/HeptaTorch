# CPU I64 cumsum, explicit wire 155

This independent source layer preserves the complete frozen 1425-function parent. The only changed parent function is the outer command dispatcher, whose entire prior body remains under rankn_i64_cumsum_previous_command. Six new full bodies implement the bounded no-gradient CPU I64 operation.

The eight-word command is [155, 1, 1, input_handle, signed_dim, 0, 0, 0]. Version/action and all three reserved words are checked before handle lookup. The existing rank-N public lookup, exact I64/no-gradient admission, signed-axis normalization, descriptor allocation, lifetime rules, and transactional rollback remain in force. Scalar axes 0 and -1 are supported. Invalid axes reject with status 2; unsupported format/dtype rejects with status 7.

The result has the same shape and fresh canonical C strides, offset zero, its own Storage and Version, and version zero. Empty results retain their shape. The kernel allocates one result tensor and no intermediate tensors, caches source/output data and geometry only after allocation has completed, and scans every selected axis in order from a zero accumulator. Each input read passes the original checked logical-offset helper; arithmetic is int.add.wrap modulo 2^64. No write targets the input, public gradient, source Version, or saved graph.

The fixed actual PyTorch reference is independently recorded as 21422 cases on 1666 input geometries, including 14758 successes and 6664 IndexError rejections. It covers scalar, empty, signed axes, dense/non-dense/broadcast/overlap inputs and prefix overflow. The whole reference is immutable and no host formula supplies its expected values. A separate Python-integer consistency audit checked its 381916 returned words; that audit is not HIA or native execution.

The broad upstream schema ledger remains 0 of 2590 qualified. This layer does not implement dtype conversion, out=, floating point, autograd, resource-complete validation, or arbitrary unrepresentable empty strides. SOURCE/parser/partition status does not imply compilation or native qualification. Native and pure results require this layer's own actual identity and original full comparison gates.
