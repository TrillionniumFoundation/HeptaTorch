# BF16 ToCopy no-grad fill

The original half18 case 2827 converts float16 to bfloat16, then fills the tracked output with 2.0 under no_grad. Its original native command returns status 7 before storage changes; the Python adapter reports an overflow even though the scalar converter produces the correct value. This increment fixes the native admission path.

Only `native_f32_nograd_fill_admit_v1` changes. The new branch requires explicit no_grad, BF16 dtype 6, rank at most 4, requires_grad=1, ToCopy kind 64162 and no view flags. It then requires the complete existing normalization-cast graph traversal to return 2 and proceeds through the original Owner audit and clean-state checks. Scalar conversion, address bounds, element stores and the original single version bump remain unchanged. The high-rank F64 branch already present in the CDE/E source is preserved.

## Apply to exact source

```sh
python3 -I -S -B CHECKOUT/tools/current_runtime/bfloat16_cast_nograd_fill_source_r47_v1/APPLY_SOURCE.py \
  --repository CHECKOUT \
  --base-assembly COMBINED_OUTPUT/candidate \
  --base-index COMBINED_OUTPUT/STATIC_SOURCE_INDEX.json \
  --output FRESH_OUTPUT
```

Without `--base-index`, the input must be the fixed original half18 assembly. The entry validates complete source82/client28 inputs, exact function and owner preimages, all preserved downstream bodies, both source variants and a complete source82 inverse. It runs the fixed original 18797-byte builder with all 64 units and all 14 limits. Gate failure is retained as failure, together with candidate bytes, metrics and inverse evidence. The root revision also requires isolated Python, no site initialization, no bytecode output and no optimization flags.

## Evidence and remaining checks

The complete source entry and native admission chain were read, full-file identities were checked, and both function inverses were independently replayed. A bounded JavaScript interpretation checked the new selector and graph-result branch; a separate JavaScript structural check covered local SSA, branch and known-callee signatures. These are source checks. Python execution, original HIA source checks, cold build, final image size and original318 regression have not run against this candidate. The actual native case must verify output bytes, one version increment, retained graph behavior and repeated backward results.

The change admits this specific validated BF16 ToCopy domain. Float16, Float8 and complex dtype admission are unchanged. `HANDOFF.json` and `PACKAGE_MANIFEST.json` identify the complete published files and remaining qualification requirements.
