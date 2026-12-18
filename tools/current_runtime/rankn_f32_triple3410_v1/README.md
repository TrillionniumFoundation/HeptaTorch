# Bounded F32 third matrix-multiplication layer

This source producer takes the exact admitted 3395-function double-matmul parent and emits 3410 HIA functions. Four complete original entry bodies remain under aliases; all other 3391 original bodies stay byte identical. The new F32 domain has ranks 5 through 64 and a maximum of three matrix-multiplication layers. The existing geometry, Saved-state, ownership, incoming-edge, scalar arithmetic and contraction helpers remain in use.

Nested backward calls retain Saved values while all branches propagate. A bounded, idempotent three-level release walks both parents only after successful propagation when the outer retain flag is false. Shared intermediate values therefore remain live for every branch. The existing opcode-58 dependency scheduler is used unchanged.

Source checking verifies all function SSA, the original 2047 slot limit, complete call arities and an acyclic call graph. It also reconstructs every original parent byte. These checks do not establish numeric compatibility; new native builds and independent native/reference comparisons are required. All whole-PyTorch acceptance gates remain open.

Run with `python3 -I -S -B compose.py --parent /absolute/runtime.hepta --output /absolute/new-output`.
