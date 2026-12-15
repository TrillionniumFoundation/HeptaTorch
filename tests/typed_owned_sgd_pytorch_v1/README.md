# Public captured SGD step: original 56-case actual differential

This new-version gate exercises the actual public
`tools/current_runtime/typed_owned_sgd_pytorch_v1/client.py` entry. It retains
the old mode-zero gate and the original actual Torch reference producers.
It does not reinterpret an old PASS as a new execution.

The complete populations are domain24, weight-decay alpha-range16, and
learning-rate alpha-range16. The unchanged original readers admit all
reference files, official wheel/environment records, input populations,
and four-event schedules. Every public step goes through the real frontend,
the actual native transport, and the same captured2305 ELF used for the
preserved mode-zero run.

`derive.py` creates a separately named version of the old physical audit in
memory. Its four explicit edits account for a real empty native state key's
retained parameter reference, distinguish that state from a momentum buffer,
check its complete optimizer allocation, and describe a possible new-mode
failure correctly. The complete inverse must recover every byte of the old
audit. The original actual tensor image, public metadata, and independent
Torch state-namespace comparison remain unchanged. `case.py` additionally
requires exact equality of state-entry existence, count, and field names.

Every case preserves the original native refusal controls and complete
reclamation checks. Actual public calls are initial None, first attempt,
and an additional post-clear None control. Only the original four events
are counted as actual Torch comparisons. The post-clear call is explicitly
a native control. A mode-1 command followed by a late invalid command must
roll back the entire Owner, and each original overflow case also retains a
mode-zero atomic refusal control.

## Native execution

First run the three original gates on this same ELF and the same actual
reference bytes. Each complete gate must retain its original OPEN result
and exit code 2. Do not use `|| true`; require that exact exit status.

```sh
python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/domain_run.py \
  --binary "$application/native-first/heptatorch" --repository "$repository" \
  --reference "$references/domain24" --output "$atomic/domain24"
python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/alpha_range_run.py \
  --binary "$application/native-first/heptatorch" --repository "$repository" \
  --reference "$references/wd16" --output "$atomic/wd16"
python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/lr_range_run.py \
  --binary "$application/native-first/heptatorch" --repository "$repository" \
  --reference "$references/lr16" --output "$atomic/lr16"

python3 -I -S -B tests/typed_owned_sgd_pytorch_v1/run.py \
  --application "$application" --repository "$repository" \
  --build-repository "$repository" --reference-root "$references" \
  --atomic-records "$atomic" --output "$public56"
```

`application` is the complete fixed captured2305 paired-cold-build directory,
including both native builds, source admission, and all original process
products. The exact existing `functional_sgd120.py` build-binding helper
validates both complete parent inverses, both actual build products, and
all producer bytes before and after execution. `original-inputs.json` pins
all original gate/reader/transport sources and the captured decoder. The
frontend itself has a complete source pin in the new runner.

For fresh reference generation in CI, use the original producers with the
independently prepared fixed private CPython 3.12 and official Torch wheel:

```sh
"$torch_python" -I -B tests/typed_owned_sgd_weight_decay_v1/reference.py \
  --wheel "$wheel" --output "$references/domain24"
"$torch_python" -I -B tests/typed_owned_sgd_weight_decay_v1/alpha_range_reference.py \
  --wheel "$wheel" --output "$references/wd16"
"$torch_python" -I -B tests/typed_owned_sgd_weight_decay_v1/lr_range_streamed.py \
  --wheel "$wheel" --output "$references/lr16"
```

The first producer records the full original 216 weight-decay population
and the separate domain24 stream. The new public gate compares all domain24
rows; it does not claim to execute that producer's other 216 native cases.
The range producers retain their original complete installed-member and
official-wheel custody checks. Their transitive reference dependencies
must be supplied by the same frozen repository checkout, including
`tests/unified_owned_sgd_v1/gate_support.py`, its stream store, and the
official member manifest. No host numerical model substitutes for Torch.

## Complete recorded Owner readback

The runner performs a full readback itself. A later offline readback uses:

```sh
python3 -I -S -B tests/typed_owned_sgd_pytorch_v1/owner_replay.py \
  --native "$public56" \
  --cas-source "$repository/tests/rankn_views/owner_cas.py" \
  --output "$fresh_replay_report"
```

The reader validates every recorded request and response frame, actual
mode-1 wire selection, process termination records, every before/after
snapshot label, all atomic-error Owner/pointer equality, complete raw Owner
digests, and the exact CAS manifest/block census. The independently counted
population is 3,384 Owner observations. Replay executes neither Torch nor
the native application and does not claim to be a fresh native run.

## Observed result and limits

The local observed run used ELF SHA-256
`58478b2688ca0da187cd27c4539fe87021173aae0ad96ffc0066b61cd78c9521`
and HIA source SHA-256
`9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572`.
It passed all 56 new public-entry cases, 224 actual reference events, 168
public calls, 40 exact RuntimeErrors, 16 successful updates, and 112 None
steps. All 2,372 frames and 880 atomic refusal controls were retained. Full
readback covered 2,365,497,216 logical Owner bytes, 348 unique Owners, and
328 unique blocks. The preserved mode-zero result remains OPEN with 36
differences and zero tensor-image mismatch.

The local run used the complete independently generated and retained
actual Torch references. It did not execute Torch again locally. Fresh
reference production is a separate CI step. Neither this gate nor the
bounded frontend qualifies all optimizer features or a complete PyTorch
rewrite. Machine-readable identities are in `observed-public-step56.json`.
