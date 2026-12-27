# Current cumulative complex leaf gradient version increment

This package applies the published `complex_ad_backward_r46_v1` repair to the exact current cumulative generic source. Only this function changes in `complex_ad_high_r46_v1`; the aggregate runtime and manifest change consistently.

After the original validation and private gradient allocation, a direct kind-0 leaf with no existing gradient binding bumps the new private incoming gradient once. Existing accumulation, propagation, source and seed Versions remain on their original paths. The delta is 12 instructions, two blocks and four calls to existing imports. No function or public ABI is added.

## Source-only materialization

```sh
python3 -I -S -B materialize.py \
  --base-assembly /absolute/generic/candidate \
  --base-index /absolute/generic/STATIC_SOURCE_INDEX.json \
  --output /absolute/fresh-output
```

All 82 source and 28 client identities must match the frozen parent. Paths may differ. The original 18,797-byte builder enforces all 64 units and all 14 limits. The complete function transform and inverse, 144 fixed interpreter partitions, four rejected mutations, and 61 dependency contracts are retained. Of those contracts, 58 are byte-identical and three have only proven same-block constant reuse. The output is `candidate/{source82,client14,canonical-client14}` plus its index, proof and whole source inverse.

The archived source contracts retain complete bytes and original logical paths. New executions do not inherit historical physical file identity. The complete input-adapter control inverse is included.

## Actual recorded boundary

The current increment passed one new operator source gate with observed 180 seconds and 2 GiB, exit 0, complete 612-byte stdout and empty stderr. It contains 4,453 definitions, 45,606 blocks, 214,969 instructions and 25,222 external calls. All 28 clients are unchanged and parsed as Python.

Current cold/native qualification remains pending. The separate generic cold attempt compiled 64 objects and failed at linking. Old 16-case and 3,043-case results are not transferred. The original 16 cases and complete 3,043 population must run on the final capacity-composed image.

The compressed recorded-evidence file preserves exact controls, source receipts, cgroup observations, streams, reports and complete endpoint identities. The original 33,027,010-byte full inverse is separately indexed on the operator host. This entry reconstructs it from the supplied complete parent. It invokes no compiler, linker, native process or Torch.
