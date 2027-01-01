# Float64 rank-N SGD v4 private layout cache

The candidate extends the existing v4-only Float32 layout cache to Float64.
Its parent is the complete current4512 package whose runtime is
`2537c6e86d926061fdab3fa99d53d68c02876071da38cd4476beee4076be44ad`.
The six original shared Float64 sorting functions and all existing Float32
cache bodies are unchanged. Only `r56_sgd_rankn_make_v4` and
`r56_sgd_rankn_pointwise_layout_v4` redirect their Float64 layout call.

## Actual completed source checks

- Six new HIA helper bodies and two complete caller replacements.
- Complete forward/inverse relations, typed SSA, all reachable control flow,
  immutable cache propagation, and all eleven read-only metadata helpers.
- Fifteen predeclared HIA mutations rejected, including an entry/formal
  identifier mismatch. The original fourteen mutation purposes are retained.
- The exact complete 113-file parent is materialized as current4518 with
  four changed members: runtime, unit24, source manifest, and PROFILE.
  The other 109 complete members match byte for byte.
- The original builder checked all 64 units and all 4518 runtime bodies
  in 1.490511005 CPU seconds / 1.4911116889998084 wall seconds, within the
  original 10 CPU / 15 alarm seconds / 256 MiB source preparation limits.
  All fourteen original source/link limits are unchanged.

Current4518 runtime: 15,790,613 bytes,
`6fdffc6e34994abceaf78287c45052f66b2172f836828ad9aaf47818971634ed`.
Unit24: 256,528 bytes,
`5b14ac909c064f2f0f5e9b1362b6669cbbe3569b416fe507e76b329c7a5d0d03`.

## Execution and scope

The existing case22/23 failures remain in the parent evidence. Both fresh
original public-frame executions now PASS all sixteen frames with the unchanged
VM and the original 20,000,000-step / 90 CPU / 120 alarm / 150 outer seconds /
2 GiB limits. CHECK_PUBLIC.v10 changes only the exact candidate runtime pin
and function population from the original v9 observer.

| Original case | CPU seconds | Wall seconds | Decay/maximize steps | Public frames |
| --- | ---: | ---: | ---: | ---: |
| 22: Float64 rank64 transposed | 16.792301358 | 16.79455183400205 | 5,973,059 | 16/16 |
| 23: Float64 rank64 strided | 16.681835255 | 16.682915712000977 | 5,976,804 | 16/16 |

Both old executions stopped at 20,000,001 steps in the ninth frame. Both new
executions complete that frame and all seven subsequent original refusals.
The full report is [actual-cases22-23/REPORT.json](actual-cases22-23/REPORT.json).
Each complete ZIP contains all 177 original result and launcher members,
including the 172 declared result artifacts, complete before/after buffers,
traces, untruncated streams and terminal. Root read every complete member and
checked CRC, length, SHA256, archive identity and EOF before publication.
The other 26 fixtures have not been executed on this particular source pin;
the same-source all28 run is reserved for the combined native repair candidate.

An independent read of the original complete PyTorch 2.15 reference capsule
compared both new HIA cases with their fixed reference scenarios: **224 field
comparisons, zero mismatches**. Shape, strides, rank, dtype, element count,
logical value bits and version changes all match. The full comparison report
is [torch-comparison/actual-v1/REPORT.json](torch-comparison/actual-v1/REPORT.json).
The reader preserves every original field comparison; its complete forward
and inverse edits, exact new source-report pins, full sixteen-frame census,
and measured original resource checks are retained. Neither model was rerun
by this reader.

The separate native compilation repair for the existing
`sgd_scalar64_command_v1` formal/entry identifier mismatch is not included in
this candidate. It is being composed and verified separately.

The metadata-cache relation requires the admitted stable Owner and disjoint,
in-bounds metadata/scratch accesses stated in the complete relation report.
This source checkpoint does not establish arbitrary invalid-Owner equivalence,
a fresh native image, full SOURCE/Core admission, or full PyTorch coverage.
Global qualification counts and the 2590/688/17 denominators are unchanged.

## Reproduction

Use the exact current4512 unit24 file as the sole argument to
`node PREPARE_SOURCE_RELATION.js PATH_TO_UNIT24`.
The constructor `PREPARE_COMPLETE4518.py` consumes the fixed
`PREPARE_INPUTS.json`, the complete current4512 package, and the unchanged
original VM/cases/launcher plus v9 observer. It records all113 physical
bindings, complete runtime/unit/manifest/profile/observer inverses, all28
requests, and a verified complete113 ZIP. Full actual source evidence is in
`actual-package/REPORT.json`; private HIA source bodies are in `source/`.
