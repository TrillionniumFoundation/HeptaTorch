#ifndef HEPTATORCH_DEVICE_VALUE_V1_H
#define HEPTATORCH_DEVICE_VALUE_V1_H
#include <stdint.h>
#include "../dtype_properties_v1/heptatorch_dtype_properties.h"
#ifdef __cplusplus
extern "C" {
#endif
/*
 * Pure HIA value ABI. No allocation, pointers, host callback or mutable globals.
 * Descriptor: (DeviceType << 16) | uint8_t(DeviceIndex).
 * Only type codes 0..20 are admitted; bits 8..15 and 21..63 must be zero.
 * Parser starts at zero. Feed each UTF-8 byte with parse_step, then finish.
 * parse_step returns an opaque parser state, including pending errors.
 * Do not decode that state's high32 bits as a result status.
 * Supply zero or a previous parse_step result as a parser state.
 * parse_finish returns a descriptor on success. Its errors, and errors from
 * the other value entry points, carry the status code in bits32..63.
 * Successful signed property1 values use the separate encoding documented below.
 * Parsing follows the frozen release C10 grammar and int32 std::stoi range;
 * its subsequent DeviceIndex conversion keeps the low8 bits.
 * PrivateUse1 uses its initial name. Warning/context/registration state belongs
 * to the public frontend and is not provided by this immutable value ABI.
 */
#define HEPTATORCH_DEVICE_PARSE_INITIAL UINT64_C(0)
enum heptatorch_device_status {
  HTDEVICE_OK=0, HTDEVICE_TYPE=1, HTDEVICE_EMPTY=2, HTDEVICE_SYNTAX=3,
  HTDEVICE_INDEX_PARSE=4, HTDEVICE_UNKNOWN_NAME=5, HTDEVICE_INDEX_IN_TYPE=6,
  HTDEVICE_NEGATIVE_INDEX=7, HTDEVICE_ARGUMENT_MODE=8, HTDEVICE_BYTE=9,
  HTDEVICE_DESCRIPTOR=10, HTDEVICE_OPERATION=11, HTDEVICE_OFFSET=12,
  HTDEVICE_STATE=13, HTDEVICE_ORDERING=14
};
uint64_t heptatorch_device_parse_step(uint64_t state, uint64_t byte_value);
uint64_t heptatorch_device_parse_finish(uint64_t state);
/* Mode0: C10 low8 index bits. Mode1: explicit nonnegative Python int64.
 * Mode2: absent/None index; index argument is ignored. */
uint64_t heptatorch_device_from_parts(uint64_t type, uint64_t index, uint64_t mode);
/* Apply explicit string+index overload after successful parse_finish.
 * present0 means None; present1 means nonnegative int64. */
uint64_t heptatorch_device_explicit_index(uint64_t descriptor, uint64_t index, uint64_t present);
/* property0:type; 1:signed int8 index as raw two's-complement u64;
 * 2:has_index; 3:release C10/Python hash; 4:supports_as_strided;
 * 5:str length; 6:repr length; 7:type name length; 8:mkldnn notice kind.
 * Property1 may return UINT64_MAX..UINT64_MAX-127 as successful negative values.
 * The notice kind identifies the parser warning source; it does not implement
 * process-global warn-once state. */
uint64_t heptatorch_device_property(uint64_t descriptor, uint64_t operation);
/* Style0:str; 1:repr; 2:lowercase type; 3:uppercase type.
 * Returns one byte. Offsets at/after the full length return HTDEVICE_OFFSET. */
uint64_t heptatorch_device_format_byte(uint64_t descriptor, uint64_t style, uint64_t offset);
/* Operation0:eq, 1:ne; 2..5:ordering error; other values:operation error. */
uint64_t heptatorch_device_compare(uint64_t left, uint64_t right, uint64_t operation);
#ifdef __cplusplus
}
#endif
#endif
