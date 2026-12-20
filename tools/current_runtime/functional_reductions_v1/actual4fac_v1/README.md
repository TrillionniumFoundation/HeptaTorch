# Six public reduction and metadata functions

This package supplies sum, mean, cumsum, cumprod, detach, and numel through the
existing native Tensor methods. The three proposed binding files are
__init__.py, _functional.py, and _tensor.py. They are based on main
9ef66f72e291093d1096821766123c243fb5073c; the initializer preserves all eight shape
functions and all nine basic functions already exported there.

## Code and supported calls

The initializer is the complete b0582d66f372474d14c0360679c55675b91563d2 original
plus the exact 135-byte six-function export fragment. The existing shape
function bodies remain unchanged, and _functional_ops.py remains byte-identical.
The source contract checks the full inverse of the Tensor reduction changes.

sum(input) and mean(input) reduce all dimensions. Explicit dim=None selects the
same reduction; a supported integer dimension selects the native axis operation.
keepdim is accepted with an explicit dimension, including dim=None. Passing
keepdim while omitting dim raises TypeError, matching the measured Torch 2.15
calls. The sentinel distinguishes omission from explicit None in both top-level
and Tensor methods.

For all-dimension keepdim, the client constructs the native singleton views and
releases its temporary public handles in the same transaction. F32's existing
low-rank path is retained; the generic path uses the native unsqueeze commands.
The wrapper computes no tensor values or gradients in Python.

cumsum(input, dim) and cumprod(input, dim) forward to the native scans.
detach(input) returns the native untracked storage alias. numel(input) returns
the native metadata count as an int.

These functions expose the methods' existing admitted runtime domains. The
package does not add dtype, out, device, or arbitrary tuple-dimension overloads.
It leaves default runtime selection unchanged. The successful records here bind
the explicitly selected 4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef
runtime; it contains 13,836,288 bytes. It is not replaced by another image during
record verification.

## Actual finite evidence

The successful native run contains 74 numerical/metadata cases, 18 parameter
controls, 92 cleanly terminated sessions, and 1,902 complete frames. The
independent Torch run uses 2.15.0+cpu, Git version
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, and passes the same canonical 74 + 18
invocations. Their full comparison has 1,418 checks and zero mismatches, including
values, gradients, shape, strides, dtype, leaf/gradient flags, seed preservation,
storage offsets, and expected exception classes where applicable.

| Operation | Cases | Dtypes in this finite matrix |
| --- | ---: | --- |
| sum | 24 | F32, F64 |
| mean | 24 | F32, F64 |
| cumsum | 4 | F32, F64 |
| cumprod | 6 | F32, F64 |
| detach | 4 | F32, F64 |
| numel | 12 | bool, I64, F32, F64 |

The original 74 numerical expectations are unchanged. The canonical fixture
adds explicit dim=None to eight keepdim calls and adds eight parameter controls.
Its whole-source derivation and inverse are retained.

### Earlier failures remain failures

All three earlier native runs remain in the archive: two 7cf5 runs and one d200
run each passed 70/74 cases, with four tracked F64 keepdim failures. Their entire
request/response streams, case observations, traceback text, controls, and
terminal records are preserved.

The first actual Torch run passed 66/74 cases and rejected eight calls that
provided keepdim without dim. That run remains intact. The successful successor
uses the explicitly documented canonical calls; it does not replace the failed
history or alter numerical expectations. The d200 keepdim diagnostic also retains
its actual exit 1.

The first peer record reader expected the diagnostic to exit 0 and assumed an
unrecorded timeout field in the old Primary controller. Its failed exit 1,
complete source and streams are retained under development/. The corrected reader
checks the actual exit 1 and exact original controller schema; no native, Torch,
fixture, or numerical assertion was changed for that correction.

## Complete archive and portable verification

The archive contains every one of the source task's 2,911 original files,
10,930,677 logical bytes, including both Primary failures, the full remote
transport package, all 1,412 recovered H originals, all three native images'
test records, both Torch attempts, every source derivation, and all collector
SDK receipts. File contents, modes, source identities, and archive membership
are verified in full. The full native executables and Torch installation are
external measured inputs rather than duplicated payloads in this observation
packet.

Run from a checkout with a new output directory:

~~~sh
python3 -I -S -B tools/current_runtime/functional_reductions_v1/actual4fac_v1/verify.py --output /tmp/reductions-complete-new-recovery
~~~

The reader:

1. Restores and verifies all 2,911 files and their modes, then independently
   reconstructs the nested H archive and checks all 1,412 H originals.
2. Checks all authoritative remote terminal and stream records, original
   before/after input records, and the complete source-input byte mappings.
3. Repeats the original two-run Torch record reader with only explicit path
   substitutions, requiring its complete result to match the original.
4. Repeats the original native/Torch comparator, requiring every check and
   mismatch record to match; elapsed time and fresh physical reader identities
   are recorded separately.
5. Replays the unchanged test-body statements for all four native runs using
   the original Python encoders and response parser. Every generated outgoing
   frame must equal the stored original. It repeats the successful 4fac body
   with the newly merged bindings and requires the same 1,902 requests.
6. Decodes every complete transport record: 380 sessions / 7,734 original
   frames, including the separate diagnostic runs.

The original failed assertions, exception classes and values remain identical
during replay. Traceback text is preserved as original data; a new reader's
stack locations are not substituted into the historical failures. No tensor
executable or Torch process is launched by this command.

The independent full reader completed in 2.535559690 seconds with exit 0,
both stream EOFs and zero stderr. Its complete comparison, replay outputs,
source path inverses, control streams, and report are under evidence/.
The prior temporary-workspace reset and the exact source reconstruction are
also recorded; restored files receive fresh physical identities.

This finite observation package does not qualify source33, original35, complete
installed-distribution provenance, global ownership, default runtime promotion,
or full PyTorch replacement.
