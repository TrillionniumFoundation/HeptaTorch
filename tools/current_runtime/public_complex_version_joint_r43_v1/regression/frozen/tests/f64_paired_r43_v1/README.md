# Paired F64 and live-client qualification

These controllers execute HIA tensor operations. Frozen actual-PyTorch comparisons, rational/invariant checks and exact wire replay retain their separate roles.

Use the source/image/client identities from the [native increment](../../tools/current_runtime/f64_paired_joint_r43_v1/README.md). All output paths below must be fresh and absolute. `HT_PAIR_SHA` is `b2f3dfcfa10eb8e68f4b755a5bc994364dfafdc0a95fe8baccf9c9755702eb5c`; `HT_PAIR_CLIENT` contains the qualified fourteen-module `heptatorch/` directory.

```sh
python3 -I -S -B tests/f64_paired_r43_v1/frozen16/native_live14.py \
  --client "$HT_PAIR_CLIENT" --binary "$HT_PAIR_BINARY" \
  --expected-image-sha256 "$HT_PAIR_SHA" --output "$HT_LIVE16_OUTPUT"

python3 -I -S -B tests/f64_paired_r43_v1/run_controls.py \
  --client "$HT_PAIR_CLIENT" --binary "$HT_PAIR_BINARY" \
  --expected-image-sha256 "$HT_PAIR_SHA" --output "$HT_CONTROLS40_OUTPUT"

python3 -I -S -B tests/f64_paired_r43_v1/test_live.py \
  --client "$HT_PAIR_CLIENT" --binary "$HT_PAIR_BINARY" \
  --expected-sha256 "$HT_PAIR_SHA" --output "$HT_LIVE32_OUTPUT"

python3 -I -S -B tests/f64_paired_r43_v1/reference_lifetime.py \
  --client "$HT_PAIR_CLIENT" --binary "$HT_PAIR_BINARY" \
  --sha256 "$HT_PAIR_SHA" --output "$HT_REFERENCE14_OUTPUT"
```

`frozen16/native.py` remains the complete original thirteen-module controller. `native_live14.py` differs by one client-module-count admission line; `LIVE14_TRANSITION.json` verifies the complete byte inverse. The reference, observer, numerical/state checks, lifetime checks and wire replay are identical. The original controller continues to run with the exact thirteen-module client restored by the R42 entry.

`run_controls.py` uses all sixteen frozen forward observations under no-grad and 24 independently specified SavedVersion/freed-graph cases. `test_live.py` covers the tracked view route and live sibling behavior. `reference_lifetime.py` repeatedly gets a cached gradient, revokes and re-publishes its public handle, clears the private binding, and verifies held-gradient survival and final exact stale status 1.

The low-rank100, replay100 and negative12 programs remain in `tests/f64_semantics_r43_v1/`; supply this increment's exact image and final client to rerun them. Existing Python suites use `HEPTATORCH_GRAD_TEST_BINARY` and `HEPTATORCH_GRAD_TEST_SHA256`; the assignment suite now has 38 tests because the owned-reference acknowledgment correction adds three focused cases.
