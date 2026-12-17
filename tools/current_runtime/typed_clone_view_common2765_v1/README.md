# Direct typed view support on the complete common2765 runtime

This composer produces one complete 2,776-function HIA source from the exact common2765 parent and the exact typed direct-view2743 component. It preserves every current parent byte under a complete inverse. Source admission was executed successfully; a new cold build and new numerical/Owner gates qualify the resulting image separately.

## Fixed complete sources

| Role | Bytes | SHA-256 |
| --- | ---: | --- |
| Current complete2765 parent | 9,054,234 | `500767f842d772ca4e4870e3ad63983d6c3a0ebba3259ab8abcb204df8fcee44` |
| Shared typed component ancestor2732 | 9,043,306 | `42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea` |
| Original direct-view2743 donor | 9,070,666 | `f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6` |
| Combined complete2776 source | 9,081,530 | `89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2` |

The full source base is common2765. The shared typed component ancestor is 2732; the common2711 and typed2732 full sources are different branches. The current runtime is not replaced with the older donor image.

## Exact merge

The original 2743 component changes eight functions, retains eight complete old bodies under distinct aliases, and adds three helpers. This composer first reconstructs all 9,043,306 ancestor bytes from that component. It maps every full old component body to the current parent and requires byte equality before transplanting its replacement.

| Original2743 target | Current target |
| --- | --- |
| `typedclone2696_source_valid` | `typedclone2711_source_valid` |
| `typedclone2696_backward` | `typedclone2711_backward` |
| `u1542_rankn_adview_view_valid` | Same name |
| `rankn_descriptor_valid` | Same name |
| `u1542_rankn_adview_or_original_descriptor_valid` | Same name |
| `private_tensor` | Same name |
| `clonelifetime2667_gc_tensor_row_release` | `tensor_row_release` |
| `stridedretain60025_target_valid` | Same name |

The existing typed clone namespace is `typedclone2711_`; the new view namespace is `typedview2765_`. The collector retains the complete current `tensor_row_release` fallback. The old donor census alias `clonemix2670_previous_stridedchain2414_incoming_valid` is absent in 2765. Its whole 3,870-byte body equals the existing `stridedchain2414_incoming_valid` after renaming the declaration, so the new view call uses the existing current census. Every actual source edit is counted and completely reversed.

The successor has eight replacements, eight complete current-body aliases and three new helpers: `view_valid`, `view_selected`, `view_structure`. All 2,757 other parent functions remain byte-identical. The four low-rank clone validator fixes and their eight helpers, all eight I64 gcd/lcm functions, the current command dispatcher and `f64ad_seed` each have explicit complete-body preservation records.

The source reader recovers every byte of parent2765 and every byte of donor2743 from the successor. It validates all 19 replaced/added functions with the unchanged original complete SSA/block checker, every new direct-call argument/result arity and block reachability. The complete 2,776-function native call graph is acyclic with 14,535 edges. The entire read-only view-admission closure is checked. No opcode, descriptor field or external dependency is added.

## Entry point

```sh
python3 -I -S -B tools/current_runtime/typed_clone_view_common2765_v1/compose.py \
  --parent /absolute/common2765/aggregate.hepta \
  --ancestor /absolute/typed2732/aggregate.hepta \
  --view /absolute/directview2743/aggregate.hepta \
  --output /absolute/fresh/common2776
```

The API is `compose(parent, ancestor, view) -> (source_bytes, report)`. Output contains `aggregate.hepta` and `source-admission.json`. Reproduce the fixed donor with the original `tools/current_runtime/typed_clone_view_v3/compose.py --parent ... --output ...`.

## Cold native build

The cold builder accepts the same three complete source inputs, the fixed native compiler and image16 linker, and the checkout containing its support producers:

```sh
python3 -I -S -B tools/current_runtime/typed_clone_view_common2765_v1/build.py \
  --parent /absolute/common2765/aggregate.hepta \
  --ancestor /absolute/typed2732/aggregate.hepta \
  --view /absolute/directview2743/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --repo-root /absolute/HeptaTorch \
  --output /absolute/fresh/typed-view2776-build
```

It records all sixteen complete inputs before and after source composition, partitioning and native compilation. Every compiler and linker process must complete with zero exit, both streams at EOF and empty stderr. The output retains the aggregate, partition, complete objects, linked executable and all original process streams. The native image identity and unit count are read from that actual build. A successful build alone does not provide numerical qualification.

## Bounded behavior and execution gates

The transferred native path is a direct differentiable view of a contiguous Half/BFloat16 leaf, followed by one or more clones with retained clone gradients. The donor bounds remain rank 5..64, leaf 256 elements and view 4,096 elements. View-retained gradients, nested views, views of clones and low-rank views are outside this new path. Existing rank 0..4 leaf-to-clone behavior is preserved by whole-body proof and still requires its original gate on the new image.

The independent 96-case reference producer is `tests/typed_direct_view_clone2743_v1` at commit `d218fa7d4679fc9bc10f9a6d13f0578f1866f95d`. Its two half dtypes, ranks 5/64, transpose and offset-overlap geometries, clone depths 1..3, middle clearing and optional early public-view release must be observed using actual fixed Torch. The original eleven provenance predicates and full 17,467-file/12,567-wheel-member private custody remain required. Python wrapper lifetime is not a native Owner reference count.

No old normal4, retained48, inline60, F32, GCD or F64 numerical result is transferred. The source report keeps `runtime_qualified`, `numerical_qualifications_transferred` and `full_pytorch_rewrite_complete` false.
