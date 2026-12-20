# Functional selection over the native HIA runtime

The live Python package exposes `select`, `narrow` and `unbind` as Tensor methods and module functions. Selection returns native storage aliases with the original strides and version identity. `unbind` returns a tuple and releases already-created aliases if construction fails. Integral rank-N aliases use the dtype-appropriate native route.

The [complete nested-view HIA candidate](../../tools/current_runtime/f64_nested_view_ad_v1/) supplies the bounded F64 nested-view reverse gradients. Its source SHA256 is `6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7`; its 13,881,344-byte Linux x86-64 native image is `daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0`.

## Execute the public entry

Restore that candidate using its own documented reader, then choose an absent output directory:

```sh
python3 -I -S -B tests/python_functional_selection_v1/run.py \
  --image /absolute/path/to/cold-candidate-v2-v1/native/heptatorch \
  --output /absolute/path/to/new-selection-run
```

The entry checks all ten live binding files against the exact bytes used in the recorded candidate execution. It copies those files and the unchanged frozen runner and fixture into the new output directory, runs the native image, preserves both process streams and every native transport frame, and invokes the independent result reader. It checks public input identities before and after execution. It performs no automatic request retry.

The fixture contains 114 cases and 29 argument controls. Cases cover method and functional calls, negative dimensions and indices, scalar results, empty dimensions, noncontiguous and overlapping views, intermediate release, retained output gradients, and F32/F64/Int64/Bool inputs. The fixed reference is the actual Torch 2.15.0+cpu run at git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, preserved in [the integral-gradient packet](../../tools/current_runtime/rankn_integral_gradient_query_v1/) at commit `7a83f0b3785042e6c2040b72d99d11f208ac17dc`. Its original case results, control results, report and input snapshots are copied byte-for-byte into `torch-reference/`.

## Independently check recorded results

```sh
python3 -I -S -B tests/python_functional_selection_v1/verify_results.py \
  --matrix /absolute/path/to/selection-results \
  --bindings /absolute/path/to/HeptaTorch/bindings/python/heptatorch \
  --output /absolute/path/to/new-verification
```

The reader compares every tensor's dtype, shape, strides, storage offset, gradient flags and complete value words. It independently checks storage/version alias relationships and all 29 exception classes against the fixed reference. A control passes only when its exception type matches; the original runner's broad exception capture is insufficient on its own. The reader also checks all 143 session terminals and parses all 3,875 recorded frames through the unchanged native response parser.

The native candidate supports the recorded bounded CPU domain. Tracked nested F64 views remain limited to rank four and at most 256 logical elements per admitted view. General dtypes, devices, layouts, higher-order differentiation and all view/mutation overloads remain separate implementation work. The new selection admission is confined to the native strided-view entry; the original unsupported reshape control remains intact.

This entry qualifies the stated fixed matrix. The public default remains 3844 / HTOPT067, and the [17 full subsystem contracts](../../compatibility/full-acceptance.json) remain HOLD. Source33, original35, full upstream acceptance and default promotion retain their own gates.

