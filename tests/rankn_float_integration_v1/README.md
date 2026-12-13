# Registered floating successor integration checks

`build_binding.py` delegates only profile selection in the complete, byte-pinned
arithmetic cold-build reader. Every source partition, compiler and linker
stream, object, stack constraint and executable remains subject to the original
checks. The selected profile must be explicitly registered and its standalone
profile, composer, manifest, source and native identities must agree.

`legacy.py` executes the unchanged finite legacy controller in three contexts:
the exact 1317 baseline, the selected candidate alone, and the same candidate
with live rank-N objects. It delegates only that controller's cold-build
admission function; its numerical, lifetime and transaction checks are
unchanged. The original independent reader then replays all three sessions.

```sh
python3 -I -S -B tests/rankn_float_integration_v1/legacy.py \
  --profile float_core1563 \
  --binary /new/float-core/native/heptatorch \
  --build-report /new/float-core/native/build.json \
  --baseline /new/baseline1317-native/heptatorch \
  --output /new/float-core-legacy
```

Build the fixed baseline using
[`integrated_is_set_to1317_v1/BUILD.md`](../../tools/current_runtime/integrated_is_set_to1317_v1/BUILD.md).
The complete 1317 aggregate, original partition identities and expected image
remain unchanged. A copied build receipt is not an independent compilation.

The [actual core1563 result](reports/core1563-legacy.json) covers 423 frames,
1,494 original assertions, 18 numerical observations in each context, and
85 independently replayed whole-Owner rollback observations. The first adapter
run exposed a receipt-label error: it still printed the arithmetic parent's
profile digest after selecting the new profile. The corrected adapter was
executed afresh; the published report binds the actual core1563 profile digest.

These are compact execution reports. They do not contain the raw traffic and
Owner payloads, and they do not certify the complete original35 or public-F64
admission gates. Those gates remain necessary for canonical promotion.
