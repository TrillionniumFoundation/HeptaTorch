# Actual successor allocation proof for the original seven resource recipes

This module extends the source admission of the fixed 1009-function runtime.
It leaves the native HIA, both cold-built ELF images, original seven recipes,
numeric expectations, allocation thresholds, state assertions and recovery
checks unchanged.

The original backward and R3 allocation tests stopped at a source-identity
guard before exercising the relevant allocation refusal. The actual function
`scalar_previous_incoming_mark_preserve_targets` includes ELU graph operation
66 in addition to operation 44. Its outer wrapper remains byte-identical to
original800. A stale alias hash therefore cannot establish the original
allocation path on the actual successor.

## What the proof establishes

The complete actual1009-to-original800 source inverse is replayed first.
The marker proof then checks both full function bodies and proves that their
only difference is this predicate:

```text
original: graph_op == 44
actual:   graph_op == 44 or graph_op == 66
```

For every unsigned 64-bit operation other than 66, the predicates agree.
The added instructions are pure comparisons, a constant and a boolean OR.
The entire remaining body, including all call arguments, writes, allocations
and branch targets, is recovered byte-for-byte. The unchanged outer marker
wrapper is also bound.

The frozen original7 command-domain proof remains mandatory. In addition,
the actual backward budget setup captures every live descriptor from the
complete native Owner and checks operations 0/3. The R3 budget setup checks
the original live F32 operation 0/44 domain and every reachable node.
Both domains exclude 66. These observations are saved as complete compressed
Owner bytes and complete 84-word descriptor records.

The backward driver's original `geometry` function executes unchanged.
Its `run_case` differs only by calling a wrapper that performs the original
geometry calculation and adds a read-only domain observation. An independent
whole-function inverse recovers every original budget, refusal, recovery and
state assertion. The R3 original budget and all its numeric values stay exact;
the derived source-admission block records actual and historical alias hashes
separately.

The conditionally specialized historical body is a source-proof artifact.
It is never compiled, linked, selected as a tensor implementation or substituted
for the actual native function. All children execute the complete actual1009
ELF.

## Source and execution stages

`prepare.py` extends a newly created isolated successor preparation. It checks
all 206 original observer inverses, the full actual build and source chain, the
unchanged original7 command domain, six corrupted source controls and four
invalid-domain controls. It retains exact predecessor snapshots and appends
one explicit adapter derivation. It modifies only the fresh prepared candidate
and its declared source records; an already running preparation is untouched.

`run.py` executes all seven original recipes through their original three
workers and unchanged 900-second worker deadlines. It then starts
`read_record.py`, which reruns the unchanged original outer resource reader
and decodes every additional marker-domain Owner using the original derived
State decoder. The reader consumes and binds the complete execution file
census. It imports neither Torch nor the tensor runtime.

The original producer performs the original numeric, complete Owner rollback,
allocation and recovery predicates. The pure reader reruns the original outer
resource checks and the additional complete marker-domain predicates. It does
not claim to reimplement or replay every original producer assertion.

Source-only PASS does not grant native qualification. Read the executed result
and stage receipts before assigning the seven-case runtime PASS. A successful
result is specific to this actual1009 source, ELF, original command domain and
these seven recipes. It does not qualify arbitrary ELU graphs or a later
combined native image.

## Reproduction

Use isolated CPython 3.12 and fresh output directories outside the checkout.
The base preparation uses the unchanged successor preparer:

```bash
"$PYTHON312" -I -S -B tools/current_runtime/successor_admission/prepare_execution.py \
  --admission "$ACTUAL_TWO_COLD_ADMISSION" \
  --expected-admission-sha256 "$ADMISSION_SHA256" \
  --validation-source "$FIXED_VALIDATION_SOURCE" \
  --output "$FRESH_PREPARED"

"$PYTHON312" -I -S -B tools/current_runtime/successor_resource_allocation/prepare.py \
  --prepared "$FRESH_PREPARED" \
  --expected-base-preparation-sha256 "$BASE_PREPARATION_SHA256"

"$PYTHON312" -I -S -B tools/current_runtime/successor_resource_allocation/run.py \
  --prepared "$FRESH_PREPARED" \
  --expected-preparation-sha256 "$RESOURCE_PREPARATION_SHA256" \
  --output "$FRESH_EXECUTION"
```

The two preparation hashes identify the complete actual stage reports.
The input source contract is already sealed. Source changes require a new
contract and new preparation and execution evidence; earlier failures remain
failures.
