#ifndef HEPTATORCH_PUBLIC_DTYPE_ARGUMENTS_V1_H
#define HEPTATORCH_PUBLIC_DTYPE_ARGUMENTS_V1_H
#include "heptatorch_dtype.h"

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
