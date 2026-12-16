#ifndef HEPTATORCH_LAYOUT_MEMORY_FORMAT_VALUE_V1_H
#define HEPTATORCH_LAYOUT_MEMORY_FORMAT_VALUE_V1_H

/* The entire existing nine-export dtype header chain is retained. */
#include "../public_dtype_object_v1/heptatorch_dtype_object.h"

#ifdef __cplusplus
extern "C" {
#endif

/*
 * Pure uint64 scalar value metadata. No Python pointers, buffers or Owner state.
 * Success has status0 and a value in the low32 bits. Failure is status<<32 with
 * low32 zero. All arguments are checked as full unsigned64-bit words:
 *   operation >=11 -> status2, before inspecting value or index;
 *   invalid enum value -> status1, before inspecting index;
 *   invalid index -> status3.
 *
 * Layout enum order:0 Strided,1 Sparse,2 SparseCsr,3 Mkldnn,4 SparseCsc,
 *                  5 SparseBsr,6 SparseBsc,7 Jagged.
 * MemoryFormat enum order:0 Contiguous,1 Preserve,2 ChannelsLast,3 ChannelsLast3d.
 * These are source enum IDs, not initializer registration positions.
 *
 * Operations:
 *  0/1 primary-name length/ASCII byte
 *  2/3 optional-alias length/ASCII byte
 *  4/5 actual C++ enum stream-name length/ASCII byte
 *  6/7 stored fully-qualified repr length/ASCII byte
 *  8 reducer kind:0 Layout copyreg/_get_layout,1 MemoryFormat qualified name
 *  9 initializer registration position
 * 10 family count:8 Layout or4 MemoryFormat
 *
 * Every length/scalar operation requires index0. Every byte operation requires
 * index < that exact string length. Empty alias length0 succeeds and all byte
 * indices reject. Operation10 still requires a valid value and index0.
 * Maximum primary length17, alias length24, qualified repr length23.
 * Layout primary "_mkldnn" keeps its leading underscore.
 * MemoryFormat "legacy_contiguous_format" aliases enum0; it adds no enum value.
 *
 * Reducer kind is metadata describing distinct original reduction routes.
 * It does not claim pickle/copy success or materialize a Python object.
 * This ABI does not change Tensor layouts, formats, storage or allocation.
 */
uint64_t heptatorch_layout_value(uint64_t operation, uint64_t value, uint64_t index);
uint64_t heptatorch_memory_format_value(uint64_t operation, uint64_t value, uint64_t index);

#ifdef __cplusplus
}
#endif
#endif
