# HIA autograd boolean state transitions

This module implements five pure HIA exports for the six boolean fields in C10 AutogradState at fixed PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The default logical state is 45. The field order and whole upstream source texts, including the upstream license, are retained in source-contract.json and upstream-source.json.

The logical word is deliberately independent of the C++ object's memory layout. Its fields are grad mode, inference mode, forward grad mode, multithreading, view replay, and gradient layout enforcement. The optional graph execution group is outside this boolean projection.

A guard record stores the changed state, the selected field, and its previous value. Closing a guard restores only its field in the current state. Changes to other fields during the scope remain intact. Records are ordinary numeric values; the host owns thread storage, scope lifetime, and exception unwinding.

## Current verification

The source-model checker parsed and interpreted all five HIA functions, all thirteen blocks, and every instruction in 253,957 static checks. It covered all 768 guard-open combinations, all 49,152 combinations of reachable record and current state, the complete small record domain, and full-u64 boundary controls. Five deliberate source corruptions were rejected. The complete check counts and mutation evidence are in reports/autograd_boolean_state_v1/source-model-review.json.

This is authoring evidence. Native compiler, HIA shared-linker, C11/C++17 callers, actual fixed-wheel C10 state/RAII behavior, and independent raw readback still require real execution. The receiving workflow is being implemented separately.

## Integration boundary

The exports implement state transitions. Tensor consumers, InferenceMode dispatch-key behavior, Python argument parsing, Python context managers, and the graph execution group require their own integration. The public acceptance contract remains HOLD, with no native declaration, derivative, or subsystem promoted by this source commit.
