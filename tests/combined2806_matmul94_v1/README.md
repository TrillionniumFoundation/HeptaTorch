# Typed matmul94 normal public execution

The fixed plan retains the complete original 28 cases unchanged and adds all 25 F64-related geometries/refusals for each of Half and BFloat16, plus eight rounding/accumulation cases per dtype. It contains 70 supported forwards and 24 explicit shape, dtype or gradient refusals. The original observer's complete descriptor, Owner table, input preservation, input-before-output release, and final exact descriptor-page ownership predicates remain.

The observer records actual native bytes and does not compute expected matmul values. Numerical qualification uses a separate independent model and actual fixed PyTorch reference. This source alone asserts neither a successful run nor numerical compatibility.
