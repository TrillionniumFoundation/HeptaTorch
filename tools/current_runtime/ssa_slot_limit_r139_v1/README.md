# Exact per-function SSA capacity diagnostic

The fixed native compiler b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f supports highest SSA slot index 2047. Its original stack profile declares this limit. The actual current 29 objects contain 3363 defined functions, including 3335 runtime functions and 28 support functions. Every function's decoded native stack metadata agrees with the number of distinct typed value names minus one; the current maximum is 1504. Actual compiler probes accept slot indices 2046 and 2047 and refuse 2048 with exit 2 and empty output. The decoded boundary frames are 33344 and 33360 bytes.

check.py provides an explicit source diagnostic before compilation. It reads function parameter declarations, block parameter declarations and instruction result declarations; names in operand uses or JSON attributes are not counted. It keeps the original source envelope parser and original profile. This slot check supplements the native compiler and existing SSA/type/arity gates. It never replaces them or raises a native limit.

Use python3 -I -S -B check.py --source /complete/runtime.hepta --output /new/report.json. Add --unit for an exported compilation unit. A source exceeding the native slot capacity receives exit 1 and a complete FAIL_SSA_SLOT_LIMIT report naming every offending function. Valid source receives exit 0. An importing producer can call highest_slot on a complete typed function body before appending it.

The paired native diagnostic, complete all-function metadata, actual boundary source and output bytes are preserved separately in reports/ssa_slot_limit_r139_v1. This source diagnostic does not execute application workloads or claim additional PyTorch coverage.

The HIA spelling `_ = ...` discards an instruction result and declares no SSA value. The checker handles it explicitly; the complete first diagnostic-only candidate that lacked this syntax is retained as a failed candidate.
