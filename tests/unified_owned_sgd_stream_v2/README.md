# Strict streaming adapter for the original owned SGD21 gate

This independent package preserves the complete owned SGD predicate population from `f2dec02a73dd5c9d00f3eda3c33b09a230d31e56`. The original `tests/unified_owned_sgd_v1` package remains unchanged.

All 22 original source files and their manifest are byte-identical. The seven coordinator, worker, reference, comparison and support wrappers are byte-identical. Only `stream_store.py` changes, through the five explicit edits in `stream-inverse.json`: reject trailing or incomplete JSON commas, detect excess physical rows before yielding them, exhaust both sequences in equality comparisons, and verify the complete physical row count before removing a transient spool. Applying the recorded inverse reconstructs the entire original 8,550-byte adapter.

## Completed source controls

The actual isolated Python process `1a279679e1e-10ced-1d352` exited 0, with complete stdout and stderr EOF. Its 21 controls cover ten JSON inputs, seven sequence comparisons, two exact serialization cases and two cleanup cases. The original adapter's trailing-comma and hidden-row failures are preserved alongside the corrected results. The fixed adapter is 9,492 bytes, SHA256 `514b118bb2cff49404d0afb14d4022e44014ea7161657b09b2517cc1eb35f012`.

These are source controls only. No native SGD execution or Torch numerical qualification is implied. The independently reproduced original defects are also recorded at `80774bee8fa868fc6ff88c36e48bfc38d2983f7a`, under `reports/unified_owned_sgd_stream_review_v1/independent-controls-20261215`.

## Preserved numerical and lifetime scope

The run remains the original 16 selected owned SGD recipes and all five long schedules: 64, 64, 64, 64 and 32 steps, for 288 total steps, including the complete 300-prefix case. All 21 cases execute in separate native and pure-replay workers, for 42 worker receipts. The original numerical tolerances, metadata, Version, Owner, rollback, EOF and eight-table reclamation predicates remain unchanged.

The observer retains its 768 MiB address-space limit; the native child retains its independent 64 MiB limit and original ten-second read budget. The reference remains the fixed official CPU Torch 2.15.0 wheel and the original actual Torch comparisons. Historical original-build and complete-private-custody false fields are retained. A separate outer full private-installation check must qualify the actual installation before and after this run.

For the current independent execution, the intended image is source `e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d` and ELF `7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18` (2,191 functions). This package does not inherit any other image's numerical acceptance and does not claim typed optimizer support or the original full 35-case scope.

## Invocation

Use an isolated system Python for the coordinator and the independently copied private Python for the actual reference:

```sh
python3.12 -I -S -B tests/unified_owned_sgd_stream_v2/collect.py --torch-python PRIVATE/bin/python3.12 --wheel PRIVATE/pytorch-reference-wheel.whl --output FRESH_REFERENCE
python3.12 -I -S -B tests/unified_owned_sgd_stream_v2/run.py --binary FRESH_BUILD/native/heptatorch --expected-source-sha e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d --expected-native-sha 7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18 --reference FRESH_REFERENCE --torch-python PRIVATE/bin/python3.12 --wheel PRIVATE/pytorch-reference-wheel.whl --output FRESH_NATIVE
```

Every output path must be new. Only the original final status `PASS_UNIFIED_OWNED_SGD16_AND_LONG5_ACTUAL_TORCH`, all 42 successful worker receipts, full raw replay and the separate complete installation/build/source checks close this execution.

## Completed independent image-2191 execution

The later full execution and publication are complete. All 21 native cases and all 42 native/pure-replay workers passed, with fresh actual Torch comparison and complete private-installation, source and build custody. See `evidence/owned-sgd2191-complete/README.md` and its final `native-publication/qualification.json` for the exact image, actual process authorities, original denominators, complete raw archives and all Git publication streams. The source controls above remain a separate historical result.
