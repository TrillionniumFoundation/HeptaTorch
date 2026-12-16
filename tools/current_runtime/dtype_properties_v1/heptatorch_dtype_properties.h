#ifndef HEPTATORCH_DTYPE_PROPERTIES_V1_H
#define HEPTATORCH_DTYPE_PROPERTIES_V1_H
#include "../dtype_native_domain_v1/heptatorch_dtype_native.h"

/* Additive pure scalar ABI. All seven original declarations are unchanged.
 * Values are public c10 ScalarType IDs, never private Tensor wire dtype tags.
 * This entry admits 0..46. Undefined=47 and NumOptions=48 are not public dtypes.
 */
enum heptatorch_dtype_property_operation_v1 {
    HEPTATORCH_DTYPE_PROPERTY_IS_FLOATING_POINT = 0,
    HEPTATORCH_DTYPE_PROPERTY_IS_COMPLEX = 1,
    HEPTATORCH_DTYPE_PROPERTY_IS_SIGNED = 2,
    HEPTATORCH_DTYPE_PROPERTY_ITEMSIZE = 3,
    HEPTATORCH_DTYPE_PROPERTY_TO_REAL = 4,
    HEPTATORCH_DTYPE_PROPERTY_TO_COMPLEX = 5,
    HEPTATORCH_DTYPE_PROPERTY_ABBR_LENGTH = 6,
    HEPTATORCH_DTYPE_PROPERTY_ABBR_BYTE = 7
};
enum heptatorch_dtype_property_status_v1 {
    HEPTATORCH_DTYPE_PROPERTY_SUCCESS = 0,
    HEPTATORCH_DTYPE_PROPERTY_INVALID_DTYPE = 1,
    HEPTATORCH_DTYPE_PROPERTY_SIGNED_QUANTIZED_UNSUPPORTED = 2,
    HEPTATORCH_DTYPE_PROPERTY_SIGNED_BITS_UNDEFINED = 3,
    HEPTATORCH_DTYPE_PROPERTY_COMPLEX_UNSUPPORTED = 4,
    HEPTATORCH_DTYPE_PROPERTY_INVALID_OPERATION = 5,
    HEPTATORCH_DTYPE_PROPERTY_INVALID_INDEX = 6
};
#ifdef __cplusplus
extern "C" {
#endif
/* Three uint64_t arguments, one uint64_t result, ordinary SysV scalar ABI.
 * High32 is a status from this export's enum; low32 is its unsigned value.
 * Errors always have low32 zero. Successful bool properties return 0 or 1;
 * itemsize returns bytes; conversions return a public dtype ID; abbreviation
 * length returns 1..10; abbreviation byte returns one ASCII byte, without NUL.
 *
 * Validation order: operation <8, then dtype <47, then the operation's index.
 * Operations 0..6 require index=0. Operation7 requires index<abbr_length.
 * The index is bounded before subtraction, multiplication or checked shifting.
 * The ABI never allocates, formats Python/C++ exceptions or touches Owner state.
 *
 * is_signed reports distinct statuses for quantized12/13/14/16/17 and bits18..22.
 * All four complex dtypes inherit the signed trait of their real component.
 * Float8_e8m0fnu44 is floating but unsigned. Empty UInt1..7/Int1..7 C++ structs
 * have itemsize1; Float4_e2m1fn_x2 is a packed one-byte storage type.
 * to_real maps8->5,9->6,10->7,46->15 and otherwise preserves the dtype.
 * to_complex maps5->8,6->9,7->10,15->46, preserves complex dtypes, and reports
 * COMPLEX_UNSUPPORTED for every other public dtype.
 */
uint64_t heptatorch_dtype_property(uint64_t operation, uint64_t dtype, uint64_t index);
#ifdef __cplusplus
}
#endif
#endif
