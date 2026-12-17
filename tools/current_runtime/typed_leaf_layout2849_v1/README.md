# Typed leaf layout successor 2873

This candidate extends exact actual2849 (`80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07`) with bounded noncontiguous Half/BF16 leaf gradients. The frozen aggregate has 2,873 functions and SHA256 `0b778db8ef648ec5c0335d8dd7e1ab46c37f0ca26c4f6b1c847a2ca32eab68f3`.

Dense permutations preserve the leaf strides in the newly allocated gradient. Positive strides with holes produce a contiguous gradient. Both routes map leaf storage coordinates to the correct output coordinates; physical storage offsets are never used as row-major logical indices. Empty leaf tensors preserve their strides and take explicit zero-element paths through identity gradients, accumulation, and retained gradient copy/add.

The nonempty input domain is rank at most 64, logical element count at most 262,144, and positive active strides satisfying the pinned PyTorch non-overlap sufficient predicate. Some interleaved injective input layouts are still excluded because the upstream algorithm treats them as possibly overlapping and divides by storage multiplicity. Expanded or overlapping input leaves remain outside this candidate. A view address must correspond to a visible input leaf element. Original repeated-axis reductions, Half/BF16 casts, overlap additions, Storage/Version primitives, and command cleanup remain unchanged.

Seven public functions change. Their seven complete old bodies are preserved under separate aliases. Seventeen further helpers implement or derive the new admission, layout allocation, address plan, and scatter. The composer reconstructs the entire exact parent source, checks every untouched body and all nonfunction bytes, verifies the full acyclic call graph and all 2,873 SSA/block signatures, and records every exact helper derivation. Existing nonempty contiguous identity and direct-view paths use the preserved original functions.

The output gradient stores at most 524,288 data bytes. The rank-dependent geometry allocation is at most 1,088 bytes; the private address plan payload is at most 1,544 bytes. The original allocator limits and transaction retry/rollback paths remain active. The address plan is released through the original Hold release path on success. No intermediate global graph collection is introduced.

`build.py` is a complete reversible adaptation of the actual2849 cold builder. It preserves all fifteen input files, three outer child processes, full stdout/stderr capture, compiler/object/linker checks, and before/after input hashes. Its partition name is `typed-leaf-layout2873-v1` and its linker prefix is `hialeaflayout2873`. Actual object/process counts are obtained from the build, not inferred from the function count.

The adjacent source admission and the integer layout model are source-only evidence. The model checks the published four nonempty and two empty geometries, 10,235 small geometries, 74,248 storage-address/hole checks, and bounded count/rank negative cases. These results do not assert native numerical correctness, Owner atomicity, full PyTorch compatibility, or inherited regression qualification. Cold build and native fixture results must be recorded separately against the actual new ELF.

## Cold build

```sh
python -I -S -B tools/current_runtime/typed_leaf_layout2849_v1/build.py \
  --parent /absolute/path/to/exact-actual2849/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/stack-linker-session \
  --repo-root /absolute/path/to/repository \
  --output /absolute/path/to/fresh-build
```

The builder requires the original compiler `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` and image16 linker `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.
