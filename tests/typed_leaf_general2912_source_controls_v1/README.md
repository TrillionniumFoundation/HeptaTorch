# Complete emitted general-rank integer controls

The actual v3 HIA aggregate is 9,657,236 bytes, SHA-256 `9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06`, with 2,925 functions. The binder reads this complete source and verifies every byte of the 29 interpreted functions, including the unchanged prior pure geometry and checked offset routines. The selected source is 124,727 bytes, SHA-256 `9937402e3a84fb8c2ba7853cc92650c3d2ebbb4568b9a39f8a9f658ba421086f`.

## Actual result

The completed source interpretation ran for 44.55584803099919 seconds and evaluated 14,056,412 integer HIA instructions across 72 geometries. Seventy were injective and two had collisions. The population includes every rank from 1 through 64, unequal dimensions, noncoprime strides, eight active axes, singleton strides of zero and INT64_MAX, a storage window of 2^29 elements, and six-axis views with holes.

Every admitted header and every complete sorted table matched the independently published Cartesian-product oracle. All 4,789 decoder queries matched, including the hole positions 1 and 64 and the valid physical key 65 for a 64-element view. The output-axis permutation is respected: physical key 2 maps to output offset+1 equal to 2, rather than input ordinal+1 equal to 33.

Eighteen source/allocation/error controls passed. Eleven malformed header fields and one caller-count mismatch were refused. Four mutations to actual emitted HIA bodies were detected: substituting the input ordinal, clipping physical keys to logical count, omitting output injectivity, and freeing the temporary Hold without restoring state80. The allocator failure model preserves the first error3; a pre-existing error7 is not overwritten.

## Execution

Keep the six input files next to the controls: `basis-five-axis-source-controls.py`, `selected-original-hia.hepta`, `source-origins.json`, `independent-integer-oracle.py`, `bind_aggregate.py`, and `controls.py`. Then run:

```sh
python -I -S -B bind_aggregate.py --aggregate /absolute/path/to/aggregate.hepta --output /new/path/aggregate-binding.json
python -I -S -B controls.py --output /new/path/integer-controls
```

The interpreter arithmetic and block-control-flow body comes from the original five-axis controls unchanged. Three explicit substitutions select the new complete call closure and its instruction budget; reversing all three restores the whole original file. `source-origins.json` fixes all inputs and complete function bodies.

## Qualification boundary

The descriptor, getter, allocator and Hold-release contracts are explicit synthetic models. Complete synthetic memory is checked before and after temporary geometry and after table disposal. Actual Owner slot generations, extent bookkeeping, memory growth, native allocation failure and host transaction rollback still require the native gates. Native HIA and Torch were not executed by these controls, and no earlier 880-case numerical qualification is transferred. The maximum-count 262,144-point layout was covered by the earlier independent integer oracle; it was not interpreted here as emitted HIA.

The Library archive contains all original test inputs, the complete derived interpreter and inverse receipt, all 70 binary tables, all four complete mutated HIA sources, the full result, source binding, and observed execution metadata.
