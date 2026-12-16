# Complete native ScalarType domain: additive source package

This package adds two HIA entry points for the complete pinned native enum
domain. It is source only. No new native image has been compiled or executed,
no C++ reference has yet been captured, and no acceptance count is promoted.

The existing public dtype ABI is unchanged: its 47 materialized dtype IDs remain
0 through 46, and all five public exports keep their exact 16 function bodies,
including all existing raw invalid-input decisions. The aggregate contains those
16 bodies and two additional entry points:

| Entry | Admitted input IDs | Result |
| --- | --- | --- |
| `heptatorch_native_can_cast` | 0 through 47 | Packed bool/status |
| `heptatorch_native_promote_types` | 0 through 47 | Packed dtype/status |

Both use two u64 arguments and one u64 result. Status is in high32; a successful
value is in low32. Every error has low32 zero. The new header declares the full
status mapping and includes the unchanged public argument header. C/C++ callers
need the new include directory and both original public header directories.

## The concrete semantic addition

At frozen upstream commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`, ScalarType contains 47 materialized
types, followed by `Undefined=47` and the count sentinel `NumOptions=48`.
`Undefined` is therefore an admitted native enum value even though it has no
materialized public `torch.dtype` singleton. `NumOptions` is not admitted.

The two exact declarations are:

- `can_cast(ScalarType from_, ScalarType to) -> bool`
- `promote_types(ScalarType type1, ScalarType type2) -> ScalarType`

The native casting function copies the complete existing three category rules
and changes only its symbol and upper input bound. Undefined has no complex,
floating or integral category. All classification helper bodies are retained.

The native promotion entry first checks both raw bounds. It then checks whether
either operand is Undefined, including both operands together. This returns
status 3, the native declaration's unsupported-promotion error. Only two
materialized operands reach the complete unchanged public promotion function.
This preserves the upstream order: Undefined precedes equality, quantized
refusal, bit-type handling, float8 refusal, unsigned handling and table lookup.

The distinction from `c10::promoteTypes` is explicit. That internal function
returns Undefined for an Undefined operand; `at::native::promote_types` rejects
the Undefined return. The error text uses `UNKNOWN_SCALAR`, the pinned
`toString(Undefined)` result. Returning 47 or accepting (47,47) by the equality
shortcut would implement the wrong native declaration.

Sources: [enum and names](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/headeronly/core/ScalarType.h),
[casting predicates](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.h),
[promotion order](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.cpp),
[native wrappers](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TypeProperties.cpp).
The source contract records whole-file byte/hash identities, not excerpts.

## Complete source construction

`compose.py` invokes the entire unchanged original native argument composer,
retains its whole proof, and checks all transitive inputs again. The complete
27,326-byte original aggregate is recovered through a recorded whole-source
forward/positional/global inverse. The native cast function also has a complete
two-edit inverse to the existing public cast function.

The new aggregate has 18 functions, 79 blocks, 636 instructions, 27 direct calls and
71 edges. Its largest block parameter list remains 7; max SSA remains 117 and
max blocks per function remains 22. These are source facts, not compiler results.
The bounded original shared linker declares up to 32 exports; the new aggregate
declares 7. Actual stock compilation, object admission and dynamic loading are
still required before claiming those seven native symbols work.

Run the source-only constructor with isolated unoptimized Python:

```
python3.12 -I -S -B tools/current_runtime/dtype_native_domain_v1/compose.py --output SOURCE_OUTPUT
```

No existing library, reference, workflow or acceptance ledger is changed by this
package. Future integration must run the entire existing public scalar/shared/
argument gates against their original artifacts and retain their original
populations and failure classifications. Seven-export metadata requires its own
new admission/readback; a five-export receipt must not be relabeled.

## Independent actual C++ reference

`tests/dtype_native_domain_v1/reference.cpp` calls the official generated ATen
`can_cast.h` and `promote_types.h` interfaces. It does not include an HIA header,
load an HIA library, read candidate values, or implement promotion. It iterates
every api/left/right tuple in fixed ascending order: 2 x 48 x 48 = 4,608 calls.
The original materialized domain contributes 4,418 calls; Undefined adds 190.

Every returned value or exception is recorded. For C++ errors, the original
dynamic type, message, full `what()`, `what_without_backtrace()`, and all context
strings are retained as exact byte strings encoded in hexadecimal. This avoids
discarding source paths, backtraces or byte details. The collector derives packed
reference words only from those actual records; unfamiliar error text refuses
admission. It never evaluates the HIA implementation to obtain expectations.

`reference.py` builds this caller with the pinned official private wheel's
CMake configuration and C++ ABI flags. It holds the private lock before
compilation and execution. It invokes the entire original private-installation
verifier before and after, including all 12,567 immutable installed members.
It also repeats the whole existing two-commit, 15-file upstream source proof.

The collector records every actual compiler dependency and copies its full
bytes, checks every official header against the complete wheel-member anchor,
retains the complete compile and link commands, and records the executable.
Complete maps before and after the calls bind every mapped official library to
the same private wheel; other mapped files are retained as source identities.
The complete fixed wheel, private installation, dependency copies, output
directory and repository sources must all be archived by the integrating gate.
Three owned stages (configure, compile, observe) each use 180 seconds and retain
both streams and the complete original supervisor receipt. These are new
reference stages and do not change any existing native or process budget.

The official wheel is exactly
`torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl`,
209,530,490 bytes,
SHA256 `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.
The separate manifest pins the generated ATen operation headers, both ScalarType
headers, the exception/version headers, CMake configuration, and c10/Torch
libraries. Installed headers are checked against installed-wheel identities;
they are not silently substituted with similarly named Git sources.

The collector's required arguments are `--prefix`, `--wheel`,
`--copied-manifest`, `--source-evidence`, `--output`, `--cmake`, and `--cxx`.
Use the complete private environment and source evidence prepared by the existing
reference workflow; source reports alone do not create those runtime inputs.
The collector emits an OBSERVED status and never a native-schema qualification.

## Native cases and remaining qualification

`tests/dtype_native_domain_v1/cases.py` retains every native enum pair and every
declared independent raw ABI boundary. Each load has 4,608 semantic calls from
actual C++ reference data plus 2,120 raw invalid calls, for 6,728 new-entry calls.
Raw controls use 48, 63, 64, 255, 65535 and the original large u64 boundaries. They are
never cast into upstream enums. The old public ABI's separate controls still
treat 47 as invalid and remain unchanged.

Before this package can qualify any native behavior, integration must provide:

1. The complete actual C++ reference and a pure final reader of its process,
   header, library, private-installation and raw-record custody.
2. Two independent stock HIA builds and actual C11/C++17 calls to both new
   exports, including every 4,608 semantic and 2,120 independent raw request in
   each required load, with all original gate steps retained.
3. Full packed-word equality, deterministic complete compiled artifacts,
   correct seven-symbol metadata and origins, and loader lifetime checks.
4. Exact comparison of the 4,418 shared materialized rows with the complete
   original actual public reference; no transfer of old observations into the
   newly observed 190 rows.
5. A declaration binding that documents return and exception semantics. The
   packed scalar ABI does not itself construct a C++ or Python exception object.
   Full exception details are retained; no exact-message parity is claimed here.

The canonical acceptance ledgers remain at zero qualified native declarations.
These two declarations have scalar enum inputs: Tensor shape, layout and device
kernel populations do not apply to their mathematical domain. That does not
close the separate four `result_type` overloads, default-dtype state, general
promotion, or whole subsystem gates.

The public Python surface is also separate. The existing host C-API transport
only preserves call objects; its existence alone does not transfer numeric
decisions away from HIA. The current bridge still owns dtype singleton objects,
aliases, reflection, exception formatting and override/mode lifetime. Complete
dtype properties (`is_floating_point`, `is_complex`, `is_signed`, `itemsize`,
`abbr`), `to_real`/`to_complex`, type immutability and construction details,
pickle/global namespace identity, general override behavior and production
registry binding need their own implementation and actual evidence. The saved
30,186-row argument run 49802957356 remains failed at strict outcome comparison;
neither this native-domain source addition nor a host formatter correction
reclassifies it.
