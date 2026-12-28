# Complete fixed highrank196 native population

The original `highrank196` population now passes its unchanged strict comparison:
**196 observed, 196 matched, zero differences**. The plan contains 588 backward
attempts, including expected failures. Every case releases its held tensors and
calls the native audit; every batch also passes its final audit. Thirteen
sequential shards of at most sixteen cases completed in 515.513005657 seconds.

This is complete fixed-population coverage with the matching client. It is not
the original 128-case session execution, original cgroup qualification, complete
Owner-wire replay, or a complete PyTorch rewrite. The earlier low-rank 318-case
pass belongs to the earlier image and is not transferred to this image.

## Source and cold build

`apply_external_complete.py` composes the three pinned specifications from
commit `cb5f1b7e80a60e1dc535910fb71bdd9f6c16bc93` with the complete 110-file fb1b
capacity assembly. The external source modifies 35 functions, adds one helper,
and changes four client files. Thirty functions match the published preimages
directly; five explicitly preserve the existing capacity-stage shared blocks.
The fill addition targets the capacity stage's `bf16_fill_graph` shared label.
All whole-function endpoints, fragment forward/inverse operations, original
ABIs, unchanged bodies, 64 units, fourteen builder limits, and SSA declaration
uniqueness are checked. Historical packages are not modified in place.

The external source's original source-model evidence is not native qualification.
Its first actual native run found the release failure below.

`apply_view_release.py` repairs one existing function in `scan3920v1_04.hepta`:
`unifiedhalf2876_previous_tensor_row_release`. It adds two blocks and sixteen
instructions, with no new imports, functions, or client changes.

| Artifact | SHA-256 |
| --- | --- |
| fb1b parent aggregate | `68a8d603e39d8cfd348ae33c17b3991d7eefbdefd2c8f41dbe01561c9f5ba19f` |
| External aggregate before release repair | `fe099c6e51b96269a40fa26d1ad68dbe619ab9f439a1428733db06adae956b5e` |
| Aggregate after release repair | `6c9166a0494fa98bad283fb0eaffccc743b397c9c1186a1f330585e485283726` |
| Native image for the passing 196-case run | `54b9ea60d911a1a3a37286a5fe76732d3953a1e9f3108940bf12efedf74e2d38` |

The final source has 4,456 functions, 44,271 blocks, and 211,175 instructions.
All 64 compiler calls and the linker call succeeded without object reuse in
88.599273971 seconds. The local wrapper retained 600 seconds and a 4 GiB address
limit, and the original builder retained its own limits. Maximum child RSS was
171,876 KiB. The ELF is 16,740,352 bytes, leaving 36,864 bytes below the original
16 MiB limit.

## Release failure and repair

The initial external image passed eight dense/empty identity live tests, but its
196-case attempt stopped in affected shards during cleanup. It recorded 58
matching observations before the native release errors. That incomplete attempt
and its original errors are retained and are not counted as a passing suite.

The focused probe found that permutation, casting, three backward calls,
gradient values, and gradient versions all worked, with native audits passing
after every operation. Releasing the gradient-bound high-rank half view then
returned status 9. A view with no backward-bound gradient released successfully.
An explicitly diagnostic image changed error tags without bypassing branches
and located the rejection in the old private-row retention validator.

The repair preserves the original validator's successful path. Only after that
validator rejects does it check rank greater than four and named origin 112 or
113, then call the complete `stridedretain60025_chain_depth` validator. A positive
validated depth retains the internally referenced row. A failed scope or chain
check returns the original status 9. Existing half-dtype, rank bound, kind,
tracked/live/owned state, and public/internal reference checks remain intact.

| Actual focused check | Before repair | After repair |
| --- | --- | --- |
| F16/BF16, rank 5/6 permutation, three backwards, per-step/per-release audit | 0/4; view release status 9 | 4/4 |
| Same permutation probe, canonical client | Not claimed | 4/4 |
| F16/BF16, rank 5/6 transpose, saved axes, three backwards, per-release audit | Not claimed | 4/4 |
| Malformed-axis, bad-incarnation, unsupported-action and stale-handle native refusals | 10/10 rejected | Same ten statuses; all audits pass |

The 56 exact branch-model controls execute the complete edited function and
its unchanged selector functions. They cover low-rank/other-origin refusal,
zero chain-validation result, unchanged row/reference delegation, and identical
call traces on the original successful path. The old validator and full chain
validator are explicit controlled call boundaries. This finite model does not
replay their complete Owner obligations or claim native corruption resistance.

## Complete frozen comparison and evidence review

| Original group | Cases | Matched |
| --- | ---: | ---: |
| `all_float_pairs_rank1_6_three_layouts` | 132 | 132 |
| `identity_no_copy` | 12 | 12 |
| `integer_target_stops_gradient` | 24 | 24 |
| `format_copy` | 8 | 8 |
| `version_change_before_backward` | 8 | 8 |
| `failed_seed_then_valid` | 8 | 8 |
| `no_grad_forward` | 4 | 4 |
| **Total** | **196** | **196** |

This closes the 160 mismatches left by the frozen identity stage for this
specific population and retains its 36 matching cases.

The independent review confirms that all shards watched the same 120 inputs,
all current file pins still match, and the ordered IDs equal the full population
without duplicates. It re-executes the original strict comparer per case and
checks recorded differences, counts, and cleanup reports. The result is
`PASS_EVIDENCE_REVIEW`, suite `PASS`, 196 matches and zero mismatches. This is an
independent evidence check, not a second native execution.

All records are under `tests/highrank_half_r50/evidence/`:

- `external_release1_highrank196_result.json`, `_analysis.json`, and
  `_independent_review.json` retain the result and review.
- `external_release1_highrank196.xz.b64` and `_index.json` retain all 68 execution
  JSON records. Base64 then XZ decoding yields a JSON object whose `files` values
  are original UTF-8 texts, including observations, differences and shard pins.
- `external_complete1_attempt196.xz.b64` and its index retain the incomplete
  pre-repair run and real errors.
- `external_release1_live_traces.xz.b64` and its index retain 153 full files from
  the baseline, tagged diagnostic, fixed matching/canonical, transpose, and
  before/after refusal probes. Each decoded `files` entry contains original
  bytes in base64. Diagnostic images are not qualification images.
- `external_release1_source.json`, `_cold_build.json`, and
  `_local_execution.json` retain the transformation and actual cold build.

## Reproduction and separate combined stage

Start from the complete fb1b assembly. Run `apply_external_complete.py` with
`--base-assembly`, `--spec-directory`, and a fresh `--output`; the specification
directory is the published `highrank_half_complete_source_r47_v1/source/`.
Apply `apply_view_release.py` to that output with a separate fresh output.
Use `tests/highrank_half_r50/cold_build.py` with the exact compiler and linker.

Run the unchanged `tests/frozen_cast_r50_parallel.py` with that assembly/native
directory, `--basis build/highrank-basis --population highrank196 --client matching
--shard-size 16 --workers 1 --timeout 1200`, and a fresh output. Then run
`tests/highrank_half_r50/review_shards.py` against that execution and basis.
The focused tests are `view_release_probe.py`, `transpose_release_probe.py`, and
`view_release_controls.py`. The latter accepts both before/after assemblies and
their separately built native images.

`apply_external_combined.py` is a separate, strictly pinned composition with the
existing complex/real/Owner/identity combined-v3 assembly. Six functions overlap.
Five accept the external fragments directly; the backward function explicitly
carries the external initial leaf layout through both existing seed-storage
paths while preserving the extra seed-identity argument. All low-rank changes
and the canonical copy/add/helper changes are retained. The combined source has
4,456 functions, 44,313 blocks and 211,618 instructions. Its separate cold build
and native qualification are tracked by the combined-stage work; the standalone
196-case result above is not transferred to that different image.
