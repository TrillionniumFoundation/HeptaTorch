# Original fill44 and decimal controls on common1972

These are current-image execution wrappers around the unchanged original
scalar decimal/fill matrix and its complete physical replay. The current-image
build reader is pinned to d877a17477bd8f268bfcdb31e03127f327934d6cbf537e2c11c2bce54bc336fd.

No old native PASS is transferred. Runtime qualification requires running these
commands against a separately completed common1972 build. Both commands retain
actual native wire and Owner evidence and replay all original predicates.

## Decimal parser and controls

No Torch reference is required. The complete original corpus, parser/control
function, native transport, physical observer and ReplayRun execute unchanged.
The denominator is 13,206 valid integers, 272 invalid integer refusals, twelve
format refusals and the original late-overflow, stale-handle and dtype controls.

~~~sh
python3.12 -I -S -B tests/common_runtime_regressions_v1/decimal.py \
  --repository /path/to/HeptaTorch \
  --binary /path/to/common1972/native/heptatorch \
  --build-report /path/to/common1972/native/build.json \
  --output /path/to/new-decimal-record
~~~

## Original fill44 and complete replay

Use the output of tests/rankn_adview_common_v1/collect.py as the reference.
That collector actually reexecutes the frozen original 48 Torch recipes under
complete before/after private wheel custody.

~~~sh
python3.12 -I -S -B tests/common_runtime_regressions_v1/fill.py \
  --repository /path/to/HeptaTorch \
  --binary /path/to/common1972/native/heptatorch \
  --build-report /path/to/common1972/native/build.json \
  --reference /path/to/new-adview-fresh48-reference \
  --output /path/to/new-fill44-record
~~~

There are exactly two explicit dependency substitutions:

1. matrix.bind uses the complete common1972 source/build reader.
2. matrix.a.reference.verify uses the pinned fresh48 custody reader.

The second substitution is necessary because the original verify function
expects historical Node/Python custody replay receipts, while the new collector
provides actual fresh Torch execution. The historical wrapper is not executed
or imitated. The fresh observation stream must equal the original matrix's
complete frozen observation body in bytes, SHA256 and Git blob identity.

The original matrix.main, DecimalFillRun, original42 admission, all seventeen-field
comparisons, alias/Version/control/lifetime predicates, native transport and
complete wire/Owner replay retain their original function or source identity.
The original immutable capsule input pins are still checked.

The fill gate retains all 48 reference cases and executes exactly the original
44 supported native cases, 108 fills, 1,480 complete seventeen-field snapshots,
plus the original parser/control session. Cases 36–39 stay outside this gate;
the separate common AD-view gate executes those four cases.

Outputs explicitly distinguish fresh reference execution from the unexecuted
historical custody wrapper. They do not claim full PyTorch coverage.
