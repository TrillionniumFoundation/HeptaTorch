#ifndef HEPTATORCH_DTYPE_NATIVE_DOMAIN_V1_H
#define HEPTATORCH_DTYPE_NATIVE_DOMAIN_V1_H
#include "heptatorch_dtype_arguments.h"

/* These two ADDITIONAL entries accept the complete pinned native ScalarType
 * domain, including Undefined. The five public entries and their 0..46 dtype
 * domain are unchanged. NumOptions is a count sentinel, not an admitted type.
 * IDs are public c10 ScalarType IDs, never private Tensor wire dtype tags.
 */
enum heptatorch_native_scalar_domain_v1 {
    HEPTATORCH_NATIVE_SCALAR_UNDEFINED = 47,
    HEPTATORCH_NATIVE_SCALAR_NUM_OPTIONS = 48
};
enum heptatorch_native_dtype_status_v1 {
    HEPTATORCH_NATIVE_DTYPE_SUCCESS = 0,
    HEPTATORCH_NATIVE_DTYPE_INVALID_IDENTIFIER = 1,
    HEPTATORCH_NATIVE_DTYPE_QUANTIZED_PROMOTION = 2,
    HEPTATORCH_NATIVE_DTYPE_UNSUPPORTED_PROMOTION = 3,
    HEPTATORCH_NATIVE_DTYPE_FLOAT8_PROMOTION = 4,
    HEPTATORCH_NATIVE_DTYPE_UNSIGNED_PROMOTION = 5,
    HEPTATORCH_NATIVE_DTYPE_LEFT_TABLE_ASSERTION = 6,
    HEPTATORCH_NATIVE_DTYPE_RIGHT_TABLE_ASSERTION = 7
};
#ifdef __cplusplus
extern "C" {
#endif
/* Two u64 arguments and one u64 result through the ordinary SysV scalar ABI.
 * High32 is status. Successful can_cast has low32 exactly 0 or 1; successful
 * promotion has low32 a materialized ScalarType ID. Errors have low32 zero.
 * Every ID >=48 returns INVALID_IDENTIFIER before other decisions.
 * Undefined participates in the same three casting category restrictions.
 * Either Undefined promotion operand returns UNSUPPORTED_PROMOTION, including
 * (Undefined,Undefined), before equality, quantized, bit, float8 or table rules.
 * The raw ABI does not allocate or format C++/Python exception objects.
 */
uint64_t heptatorch_native_can_cast(uint64_t from_type, uint64_t to_type);
uint64_t heptatorch_native_promote_types(uint64_t left_type, uint64_t right_type);
#ifdef __cplusplus
}
#endif
#endif
