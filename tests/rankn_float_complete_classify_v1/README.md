# Final-image floating classification acceptance

These adapters execute the unchanged classification tests on the registered `float_complete1593` image, which includes the empty-tensor constructor repair. They replace only the original build-profile selector with the generic complete-build binder. All six original classification programs retain their exact SHA256 identities; numerical, layout, rollback, ownership and physical-replay predicates are unchanged.

The original execution reports remain intact. Separate `adapter.json` receipts retain all original and adapter source bytes, the complete reference-file inventory, original input/report hashes, and the bound final-image identity. Replay checks those retained bytes before and after running the original physical decoders and predicates. The generic reader validates the complete build's source partitions, compiler/linker streams, objects, stack budgets and ELF bytes.

## Retained result

`qualification.json` and `reports/` contain the fresh ai395 results and their hashes. They cover one final image:

- Source: `33b011029198fe8d4101315839be541b3e21343d5e3315472c4220249f5ce3cf`.
- ELF: `80a620e5c8270e3d5577106617f619f1b82f5b62bce4c269c436e2833af5024c`.
- Frozen registry: `5436256cd289df1e99b16da88b487a02c5a05b1cf18026d3bd7fae050c1fc87e`.

The fixed population comprises 564 F32/F64 inputs and 3,384 classification calls, producing 32,616 Boolean values. It covers all six actions, ranks 0 through 64, empty shapes, non-contiguous and zero-stride inputs, infinities, subnormal values, signed zero and signed NaNs. All 11 output fields are checked against newly collected fixed PyTorch observations. The entire 5,676-frame, 5,640-Owner execution across 36 native processes is replayed.

Controls add 106 rejected transactions, 60 retained-view classifications, 12 actual allocation failures under a 24 MiB address-space limit, and 12 smaller recoveries in those same processes. All 288 control frames and 346 Owner observations from four native processes are replayed, with complete rollback, output independence and reclamation checks.

These are finite CPU F32/F64 classification results. They do not establish full PyTorch compatibility, other dtypes or devices, mixed-dtype promotion, autograd, or acceptance of unrelated operators. Standalone parent results are not inherited. The old local raw files lost during the environment reset are not used as retained evidence.

## Reproduction

The original reference collector is `tests/rankn_float_classify_v1/reference.py`. Run it with the pinned Torch interpreter and wheel, using the shared oracle lock, before running native checks. The native adapters use only Python's standard library; they do not execute Torch.

```sh
python3 -I -S -B tests/rankn_float_complete_classify_v1/classification.py \
  --profile float_complete1593 --binary /path/to/native/heptatorch \
  --build-report /path/to/native/build.json --reference /path/to/fresh/reference \
  --output /path/to/fresh/classification

python3 -I -S -B tests/rankn_float_complete_classify_v1/classification.py \
  --profile float_complete1593 --replay /path/to/fresh/classification \
  --build-report /path/to/native/build.json --reference /path/to/fresh/reference \
  --output /path/to/fresh/classification-replay.json

python3 -I -S -B tests/rankn_float_complete_classify_v1/controls.py \
  --profile float_complete1593 --binary /path/to/native/heptatorch \
  --build-report /path/to/native/build.json --output /path/to/fresh/controls

python3 -I -S -B tests/rankn_float_complete_classify_v1/controls.py \
  --profile float_complete1593 --replay /path/to/fresh/controls \
  --build-report /path/to/native/build.json --output /path/to/fresh/controls-replay.json
```

The retained raw protocol, complete Owner blocks and process records remain on ai395 under `/home/qq/heptatorch-work/20261213-b0926bb42477/final-classification-r1`. The newly executed Torch reference is `/home/qq/heptatorch-work/20261213-b0926bb42477/classification-reference-r3`. The repository carries compact reports, source pins and the replay entry points rather than duplicate raw archives.
