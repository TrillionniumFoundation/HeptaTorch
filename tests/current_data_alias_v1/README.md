# Current-image fixed3 Tensor.data migration

This package runs the original three dense2 Half, BF16 and F64 data-alias
lifecycles on an explicitly admitted current HIA executable. The original
inputs, original lifecycle function, all fourteen-field comparisons, complete
84-word Tensor predicates, eight Owner tables, Storage bytes, independent
Version counters and release checks remain frozen.

Implementation checkpoint: the adapter's syntax, frozen identities and
reversible profile adaptation have been checked. A new native qualification
must be executed with the commands below. This checkpoint does not claim a
current-image runtime PASS or full PyTorch coverage.

## Preserved contract

The input byte strings, in original order, are 003c0080, 803f0080, and
000000000000f03f0000000000000080. Each case creates two aliases, performs four
fills and releases three public Tensors. The total is three actual native
children, six aliases, twelve fills, nine releases and forty-eight reference
snapshots containing 672 original fields.

The frozen-origin.json manifest pins fourteen complete original files from
closure commit 2da292ac2fd80706cd7cdf8889141cf3e19b7738, including Git blob
identities. Frozen files are never edited. The actual runner is the original
complete run_case function extracted from frozen/qualify.py.

The Owner reader receives only three profile substitutions: two identical
function-count comparisons and one source identity. Every other function body
must remain AST-identical, and reversing the substitutions must recover every
original byte. Current source/build admission is independently required; the
qualified data_alias HIA body must remain byte-identical. No HIA fix is included.

## Fresh reference collection

Use a fully private Python 3.12 installation with the repository's pinned Torch
wheel and its complete private-copy manifest. The collector uses the unchanged
repository environment verifier before and after the actual Torch process.
It validates all 12,567 immutable wheel members (751,277,549 bytes), private
dependency identities and modes. It records the actual interpreter confinement
probe and all four complete process receipts, stdout and stderr streams.

All output directories must be fresh. Use absolute paths:

~~~sh
python3 -I -S -B tests/current_data_alias_v1/collect.py \
  --repository /path/to/HeptaTorch \
  --prefix /path/to/private-reference \
  --wheel /path/to/pinned-torch.whl \
  --copied-manifest /path/to/private-copy-manifest.json \
  --output /path/to/fresh-data-alias-reference
~~~

The original Torch observe function executes all three inputs again. The
fresh observation stream must also equal the original 18,082-byte observation
stream. The historic stream alone is not accepted as a fresh reference receipt.

## Actual native execution and full physical replay

~~~sh
/path/to/private-reference/bin/python3.12 -I -S -B \
  tests/current_data_alias_v1/qualify.py \
  --repository /path/to/HeptaTorch \
  --binary /path/to/current-build/combined/native/heptatorch \
  --build-report /path/to/current-build/combined/native/build.json \
  --reference /path/to/fresh-data-alias-reference \
  --output /path/to/fresh-data-alias-native
~~~

The default build admission is the exact existing 1952 complete-artifact reader.
A successor such as 1972 must supply its own byte-pinned complete build reader:

~~~sh
  --build-admission /path/to/HeptaTorch/tests/your_current_build/inherited_build.py \
  --build-admission-sha256 <whole-reader-sha256>
~~~

The reader must implement current_inventory() and bind_current(build_report,
binary), retaining complete source ancestry and cold-build custody. Its result
supplies source_sha256, native_sha256 and functions. The adapter rechecks the
entire admission before and after cases.

Each original case starts its own actual native child. Every request, response,
write intent and complete compressed Owner snapshot is retained. A subsequent
offline pass regenerates every original command and runs the same unchanged
numerical and physical predicates against the complete retained wire and Owner
bytes. It consumes every frame and blob and requires byte-identical check,
event and Owner-boundary journals.

Replay starts zero children. Historical child identity fields in replay results
refer to the actual first pass. Replay is a consistency check using the original
predicates, not a second independent numerical oracle.

The final success status is
PASS_CURRENT_FIXED3_DATA_ALIAS_AND_COMPLETE_PHYSICAL_REPLAY.
The report still declares original47_48_entrances_integrated=false and
full_pytorch_rewrite_complete=false: broad original-suite entrance migration
and general data-alias coverage are separate work.
