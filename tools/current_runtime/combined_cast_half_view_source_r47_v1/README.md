# Combined retained-cast and half-view source

This source-only entry combines two complete restored assemblies: CDE822e and half18. It applies the retained-cast header and retired-parent repairs in both orders relative to the half changes, requires equality of all 82 source members, and then applies the 11 view changes and two helpers. It preserves the complete 16915-byte local-gradient union and the 7450-byte F64/half low-scatter union.

```sh
python3 -I -S -B CHECKOUT/tools/current_runtime/combined_cast_half_view_source_r47_v1/COMPOSE_RESTORED_SOURCE.py \
  --repository CHECKOUT \
  --cde-assembly RECOVERED_822E/candidate \
  --half18-assembly RECOVERED_HALF18/assembly \
  --output FRESH_OUTPUT
```

Use absolute paths. The output must be fresh and outside the inputs. Restore dependencies in separate processes first: the source-only execution hook intentionally persists for the lifetime of this Python process. `--unified-clients UNIFIED_OUTPUT` optionally selects the published unified client set. Its input directory is `canonical_client14`; assembly outputs use `canonical-client14`.

The original 18797-byte builder, 64 units and all 14 limits remain mandatory. The composer records complete two-parent inverses, input rebinding, candidate bytes and per-unit metrics before the final original source gate. Gate failure remains failure and retains those records. No compiler, linker or native process is launched.

## Verification state

Root and independent peer reviewed the complete entry and interfaces. Root also matched all eight fixed dependency byte counts and SHA256 values to complete published records. This is source review and byte verification. Python execution, the original HIA parser, combined capacity, cold build, native behavior and full SOURCE admission remain unverified. Historical 435653-byte and 6088050-byte remote proof bodies remain unavailable; this entry generates new proofs from complete parents and does not substitute for those records.

The selected 28 client files are copied unchanged. This increment does not include the separate half/BF16/Float8 frontend merge or backward diagnostic changes, and does not transfer qualifications from a previous native image.
