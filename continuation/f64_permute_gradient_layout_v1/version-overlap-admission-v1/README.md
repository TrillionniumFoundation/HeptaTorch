# Computed inverse-VJP overlap admission

This isolated SOURCE function milestone adds one narrow admission before the existing F64 in-place gradient accumulation. It applies only when the new computed=2 inverse-permute contribution reaches a leaf that already has a gradient binding. The existing dtype-generic `integer_inplace_overlap(s, prior, gradient)` is called with the prior gradient as destination and the incoming inverse view as source.

The helper preserves empty, different-storage, disjoint byte-span and identical-layout cases. Its actual dense-layout classifier recognizes dense permutations. Non-dense layouts retain the original TooHard/pass behavior; dense partial overlap retains the original error 2. There is no blanket copy or Version increment. The first-gradient path still reaches the original layout/adoption logic after the read-only binding query. Original computed=0/1 paths, the original 111 strided-view semantics, and the original cycle predicates remain unchanged.

The change is exactly one 735-byte delta in the new `f64permute_accumulate_v1` helper. The other four new helper bodies and all four previously proposed replacement functions are byte-for-byte unchanged. The saved original generator replays 625 structural/SSA/branch/forward/inverse checks and reproduces the complete 219,246-byte component exactly.

This is not a complete rebuilt image. The retained-gradient parent component must still be physically composed with this milestone before a full 64-unit construction. No CPython, compiler, native or Torch execution is claimed. The independent real fixed-Torch 16-case pressure entry records tracked/self/bound seed, noncontiguous seed, existing-gradient transpose overlap and identical-layout outcomes before a final Version contract is chosen. In particular, copying special seeds may change Storage/Version semantics; those pending actual observations are not assumed equivalent.

The original strict 54 comparisons and original observed differences remain unchanged. This candidate does not revise their verdicts.
