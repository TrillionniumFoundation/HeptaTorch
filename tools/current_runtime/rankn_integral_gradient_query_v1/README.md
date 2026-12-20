# High-rank integral gradient queries and native alias routing

This increment changes one HIA function, `gradient_get_public`, so a validated owned
Bool or Int64 tensor of rank 5–64 with no gradient, requires-grad flag, or gradient
binding returns an empty gradient query. Other cases continue through the previous
gradient implementation. No helper function is added.

The accompanying Python transport prototype routes integral aliases through the
existing native rank-N alias command. It also carries the frozen select, narrow,
and unbind test prototype. This namespace does not change the live Python exports
or the default runtime.

## Exact implementation and build

| Item | Value |
| --- | --- |
| Basis HIA source | `108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e` |
| HIA source | `4bb0f09a806906949c0283e813a1f4b6528819fd367429c5614a365fe276669d` |
| Source bytes | 11,945,530 |
| Source manifest | `e596839ad1d7315956773a63bbca67c3a54c0a535622102eb31b304407f4b37d` |
| Native image | `95b376ddb8c290af71c10d347d3368e943611d922c26044bda98bbc333fe3d9b` |
| Native image bytes | 13,864,960 |
| Cold build | 31 units, 32 native tool processes, 37 producer inputs, no object reuse |
| Changed unit | `scan3920v1_24`; 30 unit objects retain their previous identity |
| External calls | 32,554 of 32,768 |
| Required stack | 365,856 bytes |
| Resource limits | All original 14 limits unchanged |

`source/before/gradient_get_public.hepta` and
`source/after/gradient_get_public.hepta` expose the complete changed function.
The complete HIA runtime, all 31 unit sources, compiler and linker, every object,
full link request, image, build controller and build outputs are recoverable from
the public package. `verify_products.py` independently recomputes the whole runtime
inverse, every unit inverse, source envelopes, all compiler products and complete
link request.

## Recorded functional checks

| Actual run | Result |
| --- | --- |
| Frozen selection matrix on the original binary image | 102/114; all 29 controls pass |
| Integral alias routing on that image | 102/114; six integral failures move from alias creation to gradient lookup |
| Native integral getter image | 108/114; all 29 controls pass |
| Rank-N alias lifetime, full chunk reads and partial-unbind cleanup | 6/6 on each of the two recorded images |
| Repeated empty gradient queries, Bool and Int64, rank 0/4/5/6/64, empty and released-parent variants | 26/26 native and 26/26 fixed Torch |
| Existing binary arithmetic regression | 32/32 and 12/12 controls |

The 108 successful selection cases match the recorded Torch 2.15.0+cpu
observations in complete value words, shape, strides, storage offset, dtype,
requires-grad, leaf flags and recorded gradients. Runtime storage identifiers are
checked within each session rather than compared between implementations.
All 29 control exception classes also match.

Six F64 nested-view forward failures remain in **this historical image**:
`select_transpose`, `select_offset`, `select_overlap`,
`narrow_transpose`, `narrow_offset`, and `unbind_transpose`.
The fixtures and failed records are preserved. The initial helper-based
materialization exceeded the unit signature limit; its failed preparation is also
included. The successful implementation uses a single inlined function change.

## Public recovery and independent verification

Run in a new output directory outside this package:

```sh
python3 -I -S -B tools/current_runtime/rankn_integral_gradient_query_v1/verify.py --output /tmp/heptatorch-integral-query-review
```

This restores 3,766 original files / 115,360,071 bytes from the main CAS archive
and another 349 files / 1,341,753 bytes from the separately completed binary
regression. Original bytes and modes are recovered as new physical files; the
historical physical identities remain in their original records. The 24 grouped
payloads also reconstruct the complete original H and Git SDK responses.

The reader verifies all recorded raw transports: **511 native sessions and
12,851 frames**, including both earlier failures and the successful getter
regression. It parses each complete recorded response using the frozen original
response parser. This is an offline record check; it does not launch a native
image, compiler, or Torch process.

The build can be rerun from the recovered candidate and toolchain:

```sh
RECOVERED=/tmp/heptatorch-integral-query-review/custody/restored/hia-inline-candidate-and-cold-v2
python3 -I -S -B "$RECOVERED/candidate/tools/current_runtime/build.py" \
  --manifest "$RECOVERED/candidate/tools/current_runtime/source/manifest.json" \
  --source-root "$RECOVERED/candidate/tools/current_runtime/source" \
  --compiler "$RECOVERED/cold-first-v1/toolchain/stack-module-compiler" \
  --linker "$RECOVERED/cold-first-v1/toolchain/stack-linker-session" \
  --output /tmp/heptatorch-integral-query-cold-build
```

The native tools target their recorded Linux/x86-64 environment. The public
offline reader requires only the Python standard library. Exact fixed Torch
execution is retained as historical observations, not an installed-distribution
qualification. Overall status remains HOLD; default 3844/HTOPT067, source33,
original35 and the full PyTorch rewrite are not promoted by this increment.
