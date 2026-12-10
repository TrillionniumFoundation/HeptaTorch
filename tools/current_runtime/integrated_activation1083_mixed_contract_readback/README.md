# Supplemental pure reader for the frozen mixed1092 producer

The original oracle JSON includes the SHA256 of the complete cases.py source.
The generated cases.contract() object does not include that provenance member.
This explicit reader derivation supplies the actual captured source SHA256 and
compares the canonical serialization of the entire resulting object. It does
not discard unknown keys or weaken any numerical, Owner, lifecycle, process,
source-inverse, two-cold or reference-custody predicate.

The original producer and its source contract remain unchanged. This reader is
outside that original producer contract and therefore requires two separate
external pins: --expected-reader-sha256 and --expected-reader-contract-sha256.
The other original arguments --directory, --expected-report-sha256 and --output
retain their meanings. The reader reconstructs the entire original reader by an
explicit eight-replacement inverse before replay. The source controls exercise
actual production assertion AST nodes for changed values, missing and unknown
fields, changed case order, and altered reader code.

Source-only admission gives no numerical credit. A separate complete replay of
all1092 cases, all137 actual children and all original physical evidence must
finish before this derived reader can report a bounded PASS.
