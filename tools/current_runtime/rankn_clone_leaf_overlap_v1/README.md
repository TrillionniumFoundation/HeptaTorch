# Direct-leaf clone overlap extension

This isolated source successor extends protocol `60020` to valid F32 leaves
with overlapping addresses or zero strides on nonsingleton dimensions. The
inherited limit remains 256 logical leaf elements, with rank 5 through 64.
Both preserve and contiguous clone formats retain their existing native
allocation and exact value-copy paths. The existing native gradient copier
produces a contiguous independent leaf gradient for overlapping inputs.

The extension changes four functions and adds twelve private helpers and
complete previous-body aliases: 2,699 parent functions become 2,711. The
complete parent, every unchanged function, all native dependency bodies,
call signatures, and the entire u64 opcode partition are checked. Only the
declared `60020` handler's body identity changes in that partition.

The retained-view protocol `60025` keeps all its original bodies and its
nonoverlap parent/target restrictions. Its shared clone lookup is unchanged;
`60020` uses separate private lookup and drop helpers. Existing clone leaf
getter/clear refusals outside the newly overlapping domain remain refusals.
The original clone forward and gradient-copy/addition algorithms are unchanged.
No new opcode, host numeric implementation, or Torch delegation is introduced.

The general descriptor validator gains a complete structural fallback for
these legitimate leaves so their native owners can be reclaimed. Its previous
error-writing behavior is retained exactly; the whole historical validator is
not described as readonly. All original readonly contracts and the new private
admission closures satisfy the unchanged readonly instruction allowlists.

## Current evidence

The fixed actual Torch probe covers eight rank-5/rank-64 zero-stride and
positive-overlap cases, both clone formats, and four backwards per case:
8 clone calls and 32 backward calls all succeed. The original 2699 native image
refuses all eight clones with status 7 and all eight original leaf releases
with status 9. These compatibility failures and complete Owner rollbacks are
preserved. The first probe's unexpected release failure also remains preserved.

Whole source inverse, dependency closure, route proof, all five corrupted-source
controls, and the actual pinned HIA parser pass. Native compilation and numerical
qualification of this successor are still pending. The independent planned
300-case reference/gate covers all 60 admitted ranks, both formats, multiple
overlap/permutation patterns, and the exact 256-element boundary.

Parent source SHA-256:
`0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503`

Successor source SHA-256:
`d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53`

```sh
python -I -S -B tools/current_runtime/rankn_clone_leaf_overlap_v1/compose.py \
  --parent /absolute/common2699-build/aggregate.hepta \
  --output /fresh/clone-overlap-source

python -I -S -B tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py \
  --parent /absolute/common2699-build/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --output /fresh/clone-overlap-native-build
```

The cold builder preserves the entire original 2699 and image16 drivers through
explicit whole-source inverse transformations. All objects must be freshly
compiled. A build receipt alone grants no numerical qualification.
