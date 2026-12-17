# Original R3 OOM complete Owner and marker binding

`resource_mark_owner_binding.py` appends a complete raw Owner/source join at the sole source-binding hook in the original `preserve_capacity_oom_recovery` recipe. The original recipe's numerical, allocation-budget, failure, rollback, recovery and Owner assertions remain separate and unchanged.

## Complete checks

The capture requires the original R3 `owner_view05.py` (45,917 bytes; SHA-256 `4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f`). It reproduces exactly the existing five source/native/profile/tag replacements and reverses them over the entire file. Only `pin_profile` and `decode_owner` change; every original `verify_snapshot` byte and every other definition remain identical. The complete raw Owner is decoded and the complete original verifier executes before the additional marker proof.

The preserved evidence includes the entire actual 2831 and canonical 800 HIA sources, original budget and fixture, original and derived Owner modules, the complete original derivation, all five frozen marker producers, the capture/reader itself, the entire raw Owner, full decoded snapshot, full original verification, full static marker proof and full observed graph interpretation. Both parent readers independently recompute every field and compare every result. File population, mode, whole bytes, SHA-256 and complete gzip CRC/EOF are checked; missing, extra and linked evidence is refused.

`WordModel` header keys are normalized to their JSON string representation before serialization and comparison. No fields, cases, descriptor words or source predicates are removed. The decoder's pointer is an explicit zero placeholder when decoding saved raw bytes; no host pointer is claimed to have been observed by this reader. Physical source paths in the saved proofs remain explicit and are checked without relocation claims.

## Interface

```python
capture(repository, target, actual_source_bytes, canonical_source_bytes,
        budget_bytes, fixture_bytes, raw_owner, nodes, bind,
        original_owner_derivation=proof, owner_directory=adapter_output)
readback(directory, bind)
source_paths()
```

`target` is a new `actual-allocation-source-proof/observed-mark-domain` directory. Actual and canonical arguments are complete source bytes, not partial function maps. `owner_directory` contains the original Adapter's `owner_view05.py` derivation. The outer hook separately requires `sha(state.raw) == snap["full_sha256"]` for the original setup snapshot before capture.

## Observed validation and remaining boundary

The final control run exited 0 with both captured streams at EOF and empty stderr in 5.760487863999515 seconds. All bound source and input files remained identical. The positive control replays a previously captured real 699,024-byte single-literal Owner from the six-frame original transport probe, with full original verification and repeated complete source/graph readback. It does not execute a new native process, does not execute Torch and does not execute the original OOM recipe.

All 12 negative controls were actually refused. The first 11 refresh the outer evidence manifest so the complete reader must reject the mutation itself: header errno, committed marker 544, truncated raw bytes, empty or absent graph nodes, modified decoded snapshot, modified full computed result, changed original or derived source, missing evidence and undeclared evidence. A symbolic-link replacement is also refused. The original complete positive evidence is restored byte-for-byte and fully rechecked afterwards.

The actual OOM graph and the original seven numerical/resource recipes remain pending until their original driver executes and both enclosing readers complete. No full-PyTorch or original35 completion is inferred from this conditional reader/control gate.
