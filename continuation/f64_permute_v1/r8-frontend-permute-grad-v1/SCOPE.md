# Tracked permute retain_grad source repair

The actual R8 successor candidate 06a132fc2179beb5d3a3f2696d8466ce67db44b6 admitted a tracked F32 permute through opcode 116 but only set the existing F64 training marker. Its subsequent retain_grad call therefore reached the old non-F64 refusal guard.

The corrected complete candidate adds exactly four byte-level edits: a dedicated Tensor._permute_grad slot, an initial False value, the dedicated marker in the existing retain_grad guard, and assignment only after successful opcode 116 result adoption plus the complete original native metadata postcondition. The assignment admits only dtype_code 0 or 4 with requires_grad. The existing _matmul_operand marker, F64 marker, opcode 93 acknowledgement, opcode 116 axis payload, alias/Version predicates, error handling, and cleanup remain unchanged.

The repair generator executes 77 finite SOURCE checks. Its 32 marker-predicate rows and 2048 explicitly labeled abstract SOURCE guard rows establish that ordinary source paths retain their previous guard decisions. These are evaluations of the exact source predicates, not CPython or HIA executions.

The complete historical closure reads 25 immutable inputs. It replays all 113 original R8 generator checks and the embedded original 62 R7 generator checks, compares the entire original 405295-byte return with its fixed physical blob, and compares the entire new 504812-byte repair return. The closure records complete restored source bodies for the immediate R8 permute candidate, actual R8 public runtime, published R7 permute candidate, and original pre-Parameter public runtime. Its full 541639-byte return is unchanged when outer source-role order is reversed.

This remains a separate non-installable SOURCE candidate. No current native image, CPython execution, Torch result, or 27-case diagnostic result is asserted by these files. Native qualification must come from the actual successor execution using the new candidate.
