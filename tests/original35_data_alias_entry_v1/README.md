# Complete original F64/Half entry integration for data aliases

This package supplies terminal predicates and dispatcher composition for the
three original data-alias requests. It builds on the separately admitted
implementation in [original35_data_alias_successor_v1](../original35_data_alias_successor_v1/).

| Entry | Original requests | Previous successes | Previous refusals | Current successes | Current refusals | New aliases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F64 | 87 | 28 | 59 | 29 | 58 | 1 |
| Half/BFloat16 | 239 | 96 | 143 | 98 | 141 | 2 |

These are required partitions, not an execution result.

## Complete source derivation

The package reconstructs both typed-detach helper files from their original
templates using the existing byte-pinned typed_detach_integration.py. It derives
three complete functions: the F64 wrapper, Half wrapper, and Half terminal.
Every edit is recorded in entry_edits.json. Every transformation must recover
all original function bytes. Every emitted file must match its full digest
and length.

F64 retains all original arithmetic, view, square-root, negation, detach and
Bool-error predicates. Its additional hook handles only
unsupported-F64-data-alias. Half retains the existing arithmetic dispatcher
closure, six semantic successors and both detach successors, then appends the
two ordered data-alias hooks. Its terminal requires all eight success domains,
all retained Bool/private-dtype errors and the complete239 request partition.
A newly accepted alias is never counted as a passing original refusal.

Before binding a callable, entry_integration.py reads the entire prepared
parent file and compares the actual code object with freshly compiled original
source. It also binds the actual alias request, observation, frame, success and
entry methods to the pinned successor implementation. The emitted functions
retain real source filenames for independent physical method binding. Source,
build and reference bindings are checked again after execution.

## Consumer interface

The caller supplies its admitted overlay, unchanged original entry callable,
and a fresh alias Successor whose Current has already admitted the actual
source, native image and fixed reference.

~~~python
execute = entry_integration.prepare_entry(
    "f64", overlay.wrap_entry, original_entry, alias_successor
)
details = execute(original_driver)
~~~

Use "half" for the complete Half entry. Live execution and independent physical
readback use this same interface. Each entry needs a fresh alias successor so
ordered completion logs cannot transfer across children.

The result retains every original category and adds data_alias_successor and
actual_successful_data_aliases. It requires the original request denominator
and the exact current success/refusal partition.

## Validation and remaining work

The dedicated workflow checks all source inverses, genuine original callable
binding, and the actual Half terminal using one synthetic complete label
partition and17 refusal controls. These reject removed/reordered/duplicated
aliases, lost detach successes, changed old arithmetic/error domains, altered
request counts, and forged code. Synthetic rows have no tensor or reference
values and are never counted as numerical cases.

The full F64 48-case and Half 47-case suites still require current-image source
and physical admission, same-image native execution and independent replay.
Their complete readback and Original35 coordinator must consume the updated
terminal partitions. This source package grants no complete47/48,35-group or
full-PyTorch result by itself.
