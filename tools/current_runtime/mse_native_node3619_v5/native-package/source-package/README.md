# MSE3619 direct-gradient rank correction v5

This source package changes one complete HIA function, `gradient_direct`, in the admitted MSE3619 v4 source. The direct MSE gradient path now requires the parent rank to equal the broadcast rank in addition to the existing equal-numel and nonoverlap checks. A leading singleton dimension that must be reduced therefore follows the existing accumulation path. All other 3,618 complete functions remain byte-for-byte identical.

The fixed official PyTorch sources are included in full with their license and Git identities. `input_metadata.cpp` marks a rank difference for reduction; `ExpandUtils.h::_sum_to` places every leading dimension in its reduction list, including leading singleton dimensions. These source facts explain the extra rank predicate. This source package does not itself establish the resulting native floating-point output.

## Complete source gate

Invoke an isolated Python interpreter:

```sh
python3 -I -S -B compose.py --parent /absolute/path/to/l1-3602-aggregate.hepta --output /fresh/absolute/output
```

The input parent is 11,625,678 bytes, SHA256 `7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00`. The package contains all 122 original v4 source files without edits under `basis-v4/`. The original composer and all 18 original negative controls execute first. Its complete 82,538-byte proof must reproduce SHA256 `b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa`.

The new proof keeps that object unchanged as `complete_v4_source_proof`; `v4_source_proof_identity` identifies its original serialized bytes. It adds a complete original-function inverse, a complete previous-source inverse, five direct ancestor-source inverses, the original parser/call-ABI/DAG/SSA checks, and four rank-specific negative controls. The original 2,047 SSA and 16 block-argument limits remain. `rank_guard` records the exact parent-rank read, equality, conjunction, branch, and full before/after function identities. `unchanged_previous_functions` is 3618.

The source result is 3,619 functions and 11,677,464 bytes. Its SHA256 is computed by the executed gate, without rewriting the previous proof. No reference producer, public case, tolerance, wire format, numerical primitive, explicit incoming edge, or previous fallback changes.

## Qualification scope

Root's strict v4 public192 comparison retained six signed-zero target-gradient differences in the leading-singleton broadcast cases. That failure remains historical evidence. This successor is a source correction; fresh native compilation and the original strict reference comparison are required before numerical qualification. It does not qualify the original 14-field/Owner checks or the complete PyTorch rewrite. A Mac execution of this pure Python source gate does not constitute a Linux supervisor, compiler, linker, or native-runtime qualification.
