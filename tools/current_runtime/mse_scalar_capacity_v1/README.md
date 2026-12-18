# MSE scalar result with retained data capacity

This package adds two private HIA helpers. It does not alter the public MSE dispatcher or its current graph.

`mse3608_scalar_capacity(s:mutbuf, requires:u64, broadcast_numel:u64) -> u64` creates an owned F32 scalar. The logical rank is 0, the logical element count is 1, and the Tensor row's byte span is 4. When requires is 1, the existing constructor allocates exactly 4 bytes of gradient scratch.

The result's actual data allocation has `max(1, broadcast_numel) * 4` bytes. This is an allocation change, not an observation override. The ordinary allocator creates the Buffer and Storage rows with that capacity. The original Storage and Version initialization and Tensor ownership binding remain in the derived constructor.

The wrapper preserves an existing error, rejects requires outside 0/1, and rejects broadcast_numel above the original 16,777,216-element limit before multiplication. It then calls `mse3608_capacity_descriptor` with rank 0, the original shape scratch address 128, own 1, dtype 0, and the checked capacity.

## Complete derivation

The private descriptor is derived from the entire 14,438-byte `scalar_previous_typed_descriptor` body, SHA-256 `41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8`.

Its 81 explicit edits consist of one function declaration, 47 block declarations, 32 complete branch/jump lines, and the one data allocation call in block b41. Capacity is carried as a separate SSA parameter. The old data-size calculation remains; only the data allocation call consumes the capacity parameter. Tensor-span arithmetic in b44 and gradient-scratch arithmetic/allocation in b46 remain byte for byte unchanged.

The inverse restores the complete original function. The maximum block parameter count rises from 11 to 12, below the original limit of 16. The private constructor's highest SSA slot is 543, below 2047.

## Actual verification and scope

The source gate appends the two helpers to the exact actual MSE3608 source. All 3,608 original functions remain unchanged. The resulting 3,610-function source passed the original complete parser, function checks, call ABI and DAG checks, and SSA limit. Four source corruptions were rejected.

Run the source-only gate with:

```sh
python3 -I -S -B derive.py --parent /absolute/path/to/exact-mse3608-aggregate.hepta --output /new/unique/output
```

For integration into a separate complete image, `generate(original_function_bytes)` returns the complete two-function HIA source and full descriptor inverse. It accepts only the exact original body pinned above. The integrating producer must separately preserve its full parent, verify new-name absence, run its full source checks, and connect the helper to the new dedicated MSE implementation.

No native compilation, Torch collection, numerical execution, or public MSE qualification was performed by this package. Existing MSE192 failures remain unchanged. This constructor does not itself create Saved inputs or graph edges; the caller must preserve those through its own complete node implementation.

