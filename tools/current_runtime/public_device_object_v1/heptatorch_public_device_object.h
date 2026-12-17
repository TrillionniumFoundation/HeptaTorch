#ifndef HEPTATORCH_PUBLIC_DEVICE_OBJECT_V1_H
#define HEPTATORCH_PUBLIC_DEVICE_OBJECT_V1_H
/* Complete frozen header: tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h. */
#ifndef HEPTATORCH_PUBLIC_DTYPE_RULES_V1_H
#define HEPTATORCH_PUBLIC_DTYPE_RULES_V1_H
#include <stdint.h>

/* Public ScalarType identifiers. These are NOT private Tensor wire dtypes.
 * In particular public DOUBLE=7; the Tensor wire's Int32 tag is also 7.
 * Passing a private Tensor tag here without this explicit mapping is invalid.
 */
enum heptatorch_scalar_type_v1 {
    HEPTATORCH_SCALAR_BYTE = 0,
    HEPTATORCH_SCALAR_CHAR = 1,
    HEPTATORCH_SCALAR_SHORT = 2,
    HEPTATORCH_SCALAR_INT = 3,
    HEPTATORCH_SCALAR_LONG = 4,
    HEPTATORCH_SCALAR_HALF = 5,
    HEPTATORCH_SCALAR_FLOAT = 6,
    HEPTATORCH_SCALAR_DOUBLE = 7,
    HEPTATORCH_SCALAR_COMPLEXHALF = 8,
    HEPTATORCH_SCALAR_COMPLEXFLOAT = 9,
    HEPTATORCH_SCALAR_COMPLEXDOUBLE = 10,
    HEPTATORCH_SCALAR_BOOL = 11,
    HEPTATORCH_SCALAR_QINT8 = 12,
    HEPTATORCH_SCALAR_QUINT8 = 13,
    HEPTATORCH_SCALAR_QINT32 = 14,
    HEPTATORCH_SCALAR_BFLOAT16 = 15,
    HEPTATORCH_SCALAR_QUINT4X2 = 16,
    HEPTATORCH_SCALAR_QUINT2X4 = 17,
    HEPTATORCH_SCALAR_BITS1X8 = 18,
    HEPTATORCH_SCALAR_BITS2X4 = 19,
    HEPTATORCH_SCALAR_BITS4X2 = 20,
    HEPTATORCH_SCALAR_BITS8 = 21,
    HEPTATORCH_SCALAR_BITS16 = 22,
    HEPTATORCH_SCALAR_FLOAT8_E5M2 = 23,
    HEPTATORCH_SCALAR_FLOAT8_E4M3FN = 24,
    HEPTATORCH_SCALAR_FLOAT8_E5M2FNUZ = 25,
    HEPTATORCH_SCALAR_FLOAT8_E4M3FNUZ = 26,
    HEPTATORCH_SCALAR_UINT16 = 27,
    HEPTATORCH_SCALAR_UINT32 = 28,
    HEPTATORCH_SCALAR_UINT64 = 29,
    HEPTATORCH_SCALAR_UINT1 = 30,
    HEPTATORCH_SCALAR_UINT2 = 31,
    HEPTATORCH_SCALAR_UINT3 = 32,
    HEPTATORCH_SCALAR_UINT4 = 33,
    HEPTATORCH_SCALAR_UINT5 = 34,
    HEPTATORCH_SCALAR_UINT6 = 35,
    HEPTATORCH_SCALAR_UINT7 = 36,
    HEPTATORCH_SCALAR_INT1 = 37,
    HEPTATORCH_SCALAR_INT2 = 38,
    HEPTATORCH_SCALAR_INT3 = 39,
    HEPTATORCH_SCALAR_INT4 = 40,
    HEPTATORCH_SCALAR_INT5 = 41,
    HEPTATORCH_SCALAR_INT6 = 42,
    HEPTATORCH_SCALAR_INT7 = 43,
    HEPTATORCH_SCALAR_FLOAT8_E8M0FNU = 44,
    HEPTATORCH_SCALAR_FLOAT4_E2M1FN_X2 = 45,
    HEPTATORCH_SCALAR_BCOMPLEX32 = 46
};

enum heptatorch_dtype_error_v1 {
    HEPTATORCH_DTYPE_SUCCESS = 0,
    HEPTATORCH_DTYPE_INVALID_IDENTIFIER = 1,
    HEPTATORCH_DTYPE_QUANTIZED_PROMOTION = 2,
    HEPTATORCH_DTYPE_BITS_PROMOTION = 3,
    HEPTATORCH_DTYPE_FLOAT8_PROMOTION = 4,
    HEPTATORCH_DTYPE_UNSIGNED_PROMOTION = 5,
    HEPTATORCH_DTYPE_LEFT_TABLE_ASSERTION = 6,
    HEPTATORCH_DTYPE_RIGHT_TABLE_ASSERTION = 7
};

#ifdef __cplusplus
extern "C" {
#endif
/* Exact two-u64 SysV scalar functions, emitted by the native HIA compiler.
 * Success has high32==0 and low32 == bool (can_cast) or public dtype ID
 * (promote_types). Errors have high32 in the enum above and low32==0.
 * These functions allocate no Tensor/Owner and never import PyTorch.
 * Error-message formatting and Python argument parsing are separate layers.
 */
uint64_t heptatorch_can_cast(uint64_t from_type, uint64_t to_type);
uint64_t heptatorch_promote_types(uint64_t left_type, uint64_t right_type);
#ifdef __cplusplus
}
#endif
#endif

/* Complete frozen header: tools/current_runtime/public_dtype_arguments_v1/heptatorch_dtype_arguments.h. */
#ifndef HEPTATORCH_PUBLIC_DTYPE_ARGUMENTS_V1_H
#define HEPTATORCH_PUBLIC_DTYPE_ARGUMENTS_V1_H
/* Amalgamated dependency: tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h. */

/* This ABI accepts classified object tags, never CPython object pointers.
 * The old two exported type-rule functions and public ScalarType IDs remain
 * unchanged. Object identity, attribute lookup, UTF-8 error text, callbacks,
 * and Python mode stacks still require an explicit host binding.
 */
enum heptatorch_dtype_argument_tag_v1 {
    HEPTATORCH_ARGUMENT_BUILTIN_INT = 64,
    HEPTATORCH_ARGUMENT_BUILTIN_FLOAT = 65,
    HEPTATORCH_ARGUMENT_BUILTIN_BOOL = 66,
    HEPTATORCH_ARGUMENT_BUILTIN_COMPLEX = 67,
    HEPTATORCH_ARGUMENT_INVALID_VALUE = 128,
    HEPTATORCH_ARGUMENT_TORCH_FUNCTION = 129,
    HEPTATORCH_ARGUMENT_MISSING = 130
};
enum heptatorch_dtype_argument_status_v1 {
    HEPTATORCH_ARGUMENT_KEYWORD_SCAN = 8,
    HEPTATORCH_ARGUMENT_HOST_DISPATCH = 9,
    HEPTATORCH_ARGUMENT_TOO_MANY = 16,
    HEPTATORCH_ARGUMENT_MISSING_TWO = 17,
    HEPTATORCH_ARGUMENT_MISSING_ONE = 18,
    HEPTATORCH_ARGUMENT_BAD_FIRST_POSITIONAL = 19,
    HEPTATORCH_ARGUMENT_BAD_FIRST_KEYWORD = 20,
    HEPTATORCH_ARGUMENT_BAD_SECOND_POSITIONAL = 21,
    HEPTATORCH_ARGUMENT_BAD_SECOND_KEYWORD = 22,
    HEPTATORCH_ARGUMENT_DUPLICATE_FIRST = 23,
    HEPTATORCH_ARGUMENT_DUPLICATE_SECOND = 24,
    HEPTATORCH_ARGUMENT_UNKNOWN_KEYWORD = 25,
    HEPTATORCH_ARGUMENT_NONSTRING_KEYWORD = 26,
    HEPTATORCH_ARGUMENT_INVALID_ABI = 255
};
enum heptatorch_dtype_keyword_kind_v1 {
    HEPTATORCH_KEYWORD_FIRST = 1,
    HEPTATORCH_KEYWORD_SECOND = 2,
    HEPTATORCH_KEYWORD_UNKNOWN = 3,
    HEPTATORCH_KEYWORD_NONSTRING = 4
};
#ifdef __cplusplus
extern "C" {
#endif
/* api=0 can_cast; api=1 promote_types. npos/nkw describe the real call.
 * pos0/pos1 are its first two positional tags, kw0/kw1 are the values of the
 * API's exact first and second keyword names, or MISSING when absent.
 * More than two positional values are rejected before any tag is inspected.
 * The host must classify first and then second to preserve attribute-lookup
 * ordering. It may call bind with a MISSING second tag as a staged preflight.
 *
 * High32 is status. On success or KEYWORD_SCAN low32 is a bound record:
 * left ID/tag in bits0..7, right in8..15, api in16, npos in17..18.
 * All other bits are zero. Definitive errors have zero low32.
 */
uint64_t heptatorch_dtype_bind(uint64_t api, uint64_t npos, uint64_t nkw,
    uint64_t pos0, uint64_t pos1, uint64_t kw0, uint64_t kw1);
/* Scan the original keyword order only when bind reports KEYWORD_SCAN.
 * First/second keys consumed from kwargs produce zero; the first nonzero
 * status is passed intact to finish. The host supplies key text for errors.
 */
uint64_t heptatorch_dtype_keyword(uint64_t npos, uint64_t keyword_kind);
/* Consume the whole unmodified bound word, first keyword status, and a
 * boolean mode-enabled flag. After complete parsing, HOST_DISPATCH requests
 * a host callback using the original Python values and argument containers.
 * Without callbacks, call the unchanged native scalar rule. Invalid records,
 * impossible keyword errors, or mode values outside0..1 return INVALID_ABI.
 */
uint64_t heptatorch_dtype_finish(uint64_t bound, uint64_t first_keyword_error,
    uint64_t mode_enabled);
#ifdef __cplusplus
}
#endif
#endif

/* Complete frozen header: tools/current_runtime/dtype_native_domain_v1/heptatorch_dtype_native.h. */
#ifndef HEPTATORCH_DTYPE_NATIVE_DOMAIN_V1_H
#define HEPTATORCH_DTYPE_NATIVE_DOMAIN_V1_H
/* Amalgamated dependency: tools/current_runtime/public_dtype_arguments_v1/heptatorch_dtype_arguments.h. */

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

/* Complete frozen header: tools/current_runtime/dtype_properties_v1/heptatorch_dtype_properties.h. */
#ifndef HEPTATORCH_DTYPE_PROPERTIES_V1_H
#define HEPTATORCH_DTYPE_PROPERTIES_V1_H
/* Amalgamated dependency: tools/current_runtime/dtype_native_domain_v1/heptatorch_dtype_native.h. */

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

/* Complete frozen header: tools/current_runtime/device_value_v1/heptatorch_device_value.h. */
#ifndef HEPTATORCH_DEVICE_VALUE_V1_H
#define HEPTATORCH_DEVICE_VALUE_V1_H
#include <stdint.h>
/* Amalgamated dependency: tools/current_runtime/dtype_properties_v1/heptatorch_dtype_properties.h. */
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

#ifdef __cplusplus
extern "C" {
#endif
/*
 * Pure HIA parser-registration metadata, appended to the original 47 functions
 * and 15 exports without altering any original body or calling convention.
 * operation0 returns the complete count and ignores index.
 * operation1 returns the DeviceType code at parser-registration position index.
 * The original DeviceType string/byte callbacks supply the corresponding name.
 * Other operations return HTDEVICE_OPERATION << 32. For operation1 only, an
 * index at/after count returns HTDEVICE_OFFSET << 32. All arguments are u64.
 * This is immutable default-name metadata. It does not register a backend,
 * alter accelerator availability, implement a context, or store warning state.
 */
uint64_t heptatorch_device_registration(uint64_t operation, uint64_t index);
#ifdef __cplusplus
}
#endif
#endif
