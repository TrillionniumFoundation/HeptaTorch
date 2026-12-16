# Native dtype argument ABI and explicit host-assisted Python bridge

The candidate preserves all 12 original ScalarType rule functions, compiles all
16 HIA functions and five real SysV exports with both complete stock compiler
chains, and produces both dtype shared libraries with the HIA linker. The
seven-argument export exercises the actual seventh stack argument in C11,
C++17 and ctypes.

The module tools/public_dtype_bridge_v1/bridge.py is an explicit transitional
host bridge. It creates 47 dtype singletons and ten aliases. Its two callable
entry points use the separately compiled call_adapter.c extension with the
documented CPython 3.12 Limited API. This is host-assisted C API infrastructure,
not pure-HIA CPython frontend qualification. It does not replace torch, edit
the production registry, or change full-contract denominators.

The adapter uses METH_VARARGS | METH_KEYWORDS and forwards the actual positional
tuple and keyword mapping as positional objects to the existing Python _entry.
It does not bind dtype arguments, inspect keyword keys, choose type rules,
translate errors, or convert results. Native HIA code still makes argument,
keyword, dispatch-status and type-rule decisions; Python owns object access,
exception text, callbacks and mode-stack lifetime. Standard C API reference and
exception propagation carries the receiver's result or original exception.

## Complete ancestry and actual reference

The entire original shared and scalar qualifiers run before and after the added
calls, and the final pure reader runs them again. Their numeric, ELF,
process-owner, raw-byte, loader, refusal, private-reference and custody
predicates remain unchanged. Only fresh output receipt labels are adapted, with
whole-source inverses for every phase. The original 26,912 scalar C/C++ calls,
53,824 dynamic calls and all 30,186 actual Torch public observations remain
required independently.

The oracle is the previously completed actual capture, read from its full
authenticated ZIP/TAR with every member and private input checked. The 4,418
primary positional records supply all valid numeric expectations. Neither the
HIA rules nor a second promotion implementation generates them. All original
public forms, builtin type tokens, kwargs, arity, callbacks, override subclass
precedence, mode nesting and disabled-mode cases remain present.

The original nonstring-key rows stay in every population. Actual Torch first
reports the missing required positional arguments for these two recipes. An
ordinary Python def wrapper rejects their keys before entering its body. The
explicit builtin adapter corrects that host call-interface difference while
leaving _entry, all native HIA functions, and exact parser-error comparison
unchanged. No exception normalization or skipped row is added.

## Added actual populations required for qualification

Each foreign load executes 67,344 requests: all 6,728 original scalar cases,
30,186 complete public bindings, 29,902 finishes, six actual keyword records and
522 independent raw ABI boundaries. Both nonstring-key rows reach binding and
contribute to the 290 public refusal rows. Two loads per C/C++ caller and two
cold chains require 538,752 actual foreign calls, eight load/unload lifetimes,
40 export resolutions and eight missing-symbol refusals.

Each cold then runs all 30,186 unchanged public observation recipes through the
bridge in an isolated Python child without Torch or oracle inputs. Every
ordinary before/after call remains, and each native operation is retained as
eleven exact u64 words. The complete trace plan is derived again from every
authenticated actual reference record. Each cold must contain 361,866 calls:
271,570 binds, six keyword checks and 90,290 finishes. Each nonstring-key main
invocation makes two binding calls, in addition to its eight ordinary endpoint
operations. Across both colds this is 60,372 public cases, 120,744 ordinary calls
and 723,732 actual bridge-native calls. Pure readback checks every public row,
exception argument, callback event, trace extent and input identity.

All 41 original malformed-object controls remain. Three exact metadata edits
specialize the original two-export fixtures for five symbols without changing
their target predicate. Each cold also runs six no-space controls and an
exact-capacity success. There are 100 flat native calls and 18 owned process
stages: the original 16 stages plus two independently recorded host adapter
compilations. Rejected publications must preserve every output byte.

## Separate host adapter custody

Each cold compiles its own complete adapter C source with the system C compiler
and the installed CPython 3.12 development headers. The exact compiler, public
include configuration, command, owned process receipt, dependency output,
complete header bytes and binary identity are retained. Every compiler-reported
header has a complete copy under the application archive. The final pure reader
rechecks these records without importing the adapter or executing retained code.
The two independent adapter binaries and source copies must agree byte for byte.

Each actual capture also performs six host-only adapter controls: for each
public callable, raw nonstring-key/positional object forwarding, empty call
objects, and original exception identity. These twelve controls across two
colds make no HIA calls and do not contribute to any native or public-case
denominator. Their full results remain in the observation reports. Production
HIA-only ELF/linker claims refer specifically to the five-export dtype library;
the separate host adapter intentionally uses the system compiler and linker.
Native loader counters likewise refer to the HIA dtype library. They do not
claim to measure the separate CPython extension loader's internal lifetime.

The documented APIs are described in the CPython 3.12 references:

- https://docs.python.org/3.12/c-api/structures.html
- https://docs.python.org/3.12/c-api/call.html
- https://docs.python.org/3.12/c-api/module.html

## Explicit comparison boundaries

Ordinary parser errors, successful results and callback events compare in full.
For the eight NotImplemented mode errors, only the actual process-specific
object address may differ; both full messages and addresses remain in evidence.
Upstream internal promotion assertions contain a wheel build pathname. The
bridge emits its own HIA context and the same assertion side instead of
manufacturing that pathname. Both full diagnostics are retained and the text
difference is explicit. These existing boundaries are unchanged by the adapter.

Exact exception text across all cases, the full dtype property/method API,
arbitrary Tensor dispatch, an HIA-authored CPython extension and complete public
API replacement remain open. The source preflight retains all eight original synthetic
host-interface controls and adds two dtype-class error controls without loading
a native library or Torch. They remain
separate from the actual adapter controls and native results.

The dedicated workflow preserves the entire frozen shared workflow through
whole-source inversion, including both compiler chains, all eight original
gate steps and mode-preserving archive readback. It prepares the public CPython
development headers before the gates. Every added or changed source is pinned,
checked out and fully archived. The capture child uses the supported 180-second host
qualification budget; all original native, compiler and process-owner budgets
remain. Qualification requires every complete original and new actual gate,
the final pure reader and full archive. A source-only review or archived failed
run does not qualify the runtime.

## Exact dtype-class argument errors

The transitional namespace uses a private metaclass to reject ordinary dtype
construction. Frozen Torch's dtype class has the ordinary metaclass `type`.
When that class itself is passed as an invalid dtype argument, the bridge now
reports `type` instead of exposing its private `_DTypeMeta` implementation
name. The change is restricted to the exact emulated dtype class; other Python
type names, native binding decisions and complete exception records are retained.

The source preflight exercises a positional first-argument refusal and a keyword
second-argument refusal through the existing bridge entry. These two source-only
controls do not contribute to any native or public-case denominator. All sixteen
original dtype-class recipes remain within the complete 30,186-row actual capture
and strict comparison. No comparator, recipe, exception field, native function,
foreign caller, process budget or actual-call population is changed.

Saved-data diagnostic run 49810039768, job 153464357944, read all 30,186 saved
public rows and all 361,866 native trace calls from the failed first cold. It
reported exactly sixteen outcome mismatches at rows 29856--29863 and
29984--29991, with no global trace rejection. Every mismatch is one of the
original dtype-class recipes. The complete literal exception message and its
single string argument differ only in the reported type name; all remaining
row fields and every native trace word agree after retaining the original
execution-attribution fields.

The complete job log, the complete run-job response and all twenty losslessly
parsed JSON records are retained under
`reports/public_dtype_metaclass_diagnostic_v1/`. The source preflight binds all
three files, re-parses the entire log, checks every full mismatch record and raw
trace interval, and retains the full diagnostic records in its source-only
report. These checks describe the recorded historical failure. They do not
modify the strict live comparator or substitute for a subsequent complete run.
The full log retains its original UTF-8 byte-order mark.

Run 49802957356 remains a failed run at the complete outcome comparison. This
source correction does not reclassify that failure or qualify a new native or
public schema; qualification requires the entire subsequent actual workflow.
