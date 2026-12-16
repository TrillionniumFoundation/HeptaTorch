#ifndef HEPTATORCH_PUBLIC_DTYPE_OBJECT_V1_H
#define HEPTATORCH_PUBLIC_DTYPE_OBJECT_V1_H
#include "../dtype_properties_v1/heptatorch_dtype_properties.h"

/* Additive ordinary scalar SysV ABI. All eight original declarations remain
 * unchanged. The materialized public dtype domain is exactly ScalarType0..46.
 * Names come from fixed c10::getDtypeNames and the complete ScalarType enum.
 */
enum heptatorch_dtype_object_operation_v1 {
    HEPTATORCH_DTYPE_OBJECT_PRIMARY_LENGTH = 0,
    HEPTATORCH_DTYPE_OBJECT_PRIMARY_BYTE = 1,
    HEPTATORCH_DTYPE_OBJECT_ALIAS_LENGTH = 2,
    HEPTATORCH_DTYPE_OBJECT_ALIAS_BYTE = 3,
    HEPTATORCH_DTYPE_OBJECT_ENUM_LENGTH = 4,
    HEPTATORCH_DTYPE_OBJECT_ENUM_BYTE = 5
};
enum heptatorch_dtype_object_status_v1 {
    HEPTATORCH_DTYPE_OBJECT_SUCCESS = 0,
    HEPTATORCH_DTYPE_OBJECT_INVALID_DTYPE = 1,
    HEPTATORCH_DTYPE_OBJECT_INVALID_OPERATION = 2,
    HEPTATORCH_DTYPE_OBJECT_INVALID_INDEX = 3
};
#ifdef __cplusplus
extern "C" {
#endif
/* High32 is status; low32 is value. Errors always have a zero low word.
 * Validation order is operation<6, dtype<47, then index. Length operations
 * require index0 and return 1..16 for primary/enum or0..7 for an alias.
 * Byte operations require index<length and return one ASCII byte without NUL.
 * Empty aliases have length0 and reject every byte index. Index checks precede
 * all byte arithmetic and the largest executed right shift is56.
 * The entry allocates nothing, touches no Owner or CPython objects and performs
 * no dispatch. Public object allocation/reference lifetimes remain explicit
 * documented host C-API transport; all dtype/name decisions come from HIA.
 */
uint64_t heptatorch_dtype_object(uint64_t operation, uint64_t dtype, uint64_t index);
#ifdef __cplusplus
}
#endif
#endif
