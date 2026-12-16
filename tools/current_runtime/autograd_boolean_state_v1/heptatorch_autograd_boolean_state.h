#ifndef HEPTATORCH_AUTOGRAD_BOOLEAN_STATE_V1_H
#define HEPTATORCH_AUTOGRAD_BOOLEAN_STATE_V1_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Logical six-boolean projection, not the C10 object memory layout.
 * Fields: grad=0, inference=1, forward=2, multithreading=3,
 * view replay=4, gradient layout enforcement=5.
 * Valid states are 0..63; invalid input returns UINT64_MAX.
 * The host owns storage and guard lifetime. The HIA library owns transitions.
 * guard_open returns entered state in bits0..5, previous field in bit6,
 * field in bits7..9, marker in bit10. guard_close restores only that field.
 * Numeric guard records are values; they are not unforgeable handles.
 */
uint64_t heptatorch_autograd_state_default(void);
uint64_t heptatorch_autograd_state_get(uint64_t state, uint64_t field);
uint64_t heptatorch_autograd_state_set(uint64_t state, uint64_t field, uint64_t enabled);
uint64_t heptatorch_autograd_guard_open(uint64_t state, uint64_t field, uint64_t enabled);
uint64_t heptatorch_autograd_guard_close(uint64_t current, uint64_t record);
#ifdef __cplusplus
}
#endif
#endif
