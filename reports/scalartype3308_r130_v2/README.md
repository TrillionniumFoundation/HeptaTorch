# Native ScalarType 3308: source and cold build

The native HIA implementation adds can_cast and promote_types to the exact joint3294 source. It adds 14 complete functions and replaces only command; the previous command remains as a whole-function fallback and all other 3293 original bodies are unchanged. Pure classification and promotion kernels use the pinned upstream ScalarType definitions and 14-by-14 promotion table. Reference outputs are not implementation inputs.

The input domain includes all enum values 0..47, including Undefined. Request records are eight u64 words: opcode 61100 or 61101, version 1, two enums, and four zeros. Successful records return the boolean or promoted enum. Semantic errors use status7 and explicit value257..263; malformed version or reserved words use status7/value0. All existing runtime state and Owner paths are unchanged. Actual protocol and Torch equivalence qualification is separate from this build evidence.

## Actual build

The first source passed its complete gate but native-first rejected unit r130type_08. The failure, original kernels, exact launch request and whole process logs are retained in failed-v1. A single unsupported bare int.shr was replaced by the compiler's existing int.shr.checked. Dense table columns are bounded to0..13, hence the shift is bounded to0..52. The complete old kernel file is recovered by the recorded inverse. The failing unit was independently compiled after this exact correction; the full build was then rerun from a fresh root.

Job1a286816353-774e-39e4 completed with authoritative exit0, full1970-byte stdout and empty stderr, both durable and fully read. Two fresh cold builds each compiled63 units. All196 product files and their modes matched. Source10834921 bytes / SHA256 3f252d5aa12663bce8b3bdb633729c503a80365473fb117cda432ecba1eb7022. Native12255232 bytes / SHA256 dcd774f7b6541784f7f67f9c30627607baaba465033a02291b55e80b20cbd56f. All source and tool inputs were rechecked unchanged, and complete child terminals satisfied the original time, cleanup, EOF and no-stderr conditions.

## Scope

The producer is tools/current_runtime/scalartype3308_r130_v2. It takes the exact complete joint3294 aggregate as --parent and a fresh --output. The parent can be reconstructed by the portable3294 checkout profile. This commit grants source and cold-build evidence only. Numerical qualification, complete declaration registration, canonical promotion and full PyTorch completion remain independently checked. The existing canonical manifest and completion counters are unchanged.
