# F64 matrix multiplication through tracked views

This HIA increment connects admitted F64 strided and permutation views to
matrix multiplication and its reverse traversal. Three complete function
bodies change, with no added helpers or function relocations:

- `f64mmad2806_leaf_base` recognizes the validated view's dense leaf parent.
- `f64mmunary2845_input_check` validates its live edge and follows the parent,
  preserving the original Saved checks for other operations.
- `trainingf64_input_layout_step` scatters the incoming gradient into parent
  coordinates through the existing native implementation.

All 18 frozen new tests failed at matmul with status 7 on the preceding ab343
image. The final new image passes **18 / 18** plus all **345** existing cases:
**363 / 363** on that same physical image. The new cases cover left/right/both
permutations, overlapping and zero-stride views, shared parents, the same view
on both sides, dot and matrix/vector products, batch and rank-four broadcasting,
empty outputs, retain, Saved-version refusal, same-frame rollback and freed
retry. Expectations independently enumerate scalar contractions and their
coordinate Jacobians. All tensor arithmetic and differentiation execute in HIA.

| Suite | Result |
| --- | ---: |
| New matmul-view matrix | 18 / 18 |
| Previous strided matrix | 16 / 16 |
| Previous permutation matrix | 8 / 8 |
| Previous binary-view matrix | 9 / 9 |
| Existing integration regressions | 260 / 260 |
| Existing F64 lifecycle matrix | 52 / 52 |

The final source remains 3949 full functions / 3745 reachable functions, in
31 units with 32337 external calls. All original compiler, linker and stack
limits remain. The cold build executed all 31 compilers and the linker without
object reuse; measured stack requirement is 362864 bytes including its original
4096-byte reserve.

- Native, 13,774,848 bytes:
  `393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91`
- Reachable HIA, 11,857,640 bytes:
  `717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b`
- Full HIA, 12,998,619 bytes:
  `c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52`

## Reproduce

Run `prepare.py --basis /completed-public/source-strided --delta delta-v2
--output /new-source` with Python `-I -S -B`. The basis is the completed
`f64_strided_public_v1` entry's admitted source. The preparer verifies exact
parent identities, complete inverses and all units. Build that result using
the existing `scan_view_integration_v1/build.py`, the pinned completed 3924
basis and its original toolchain. `check_native.py` accepts `--repository`,
`--binary`, `--sha256`, `--runtime-source` and a new `--output`; the frozen
binding/helper repository is `../f64_strided_ad_v1/frozen-test-repository`.

The inherited domain is dense tracked F64 leaf parents, rank at most four,
at most 256 parent/view elements, and view addresses within the parent's
logical address set. Three old late-view activation refusals remain explicit
controls in the 52-case matrix. All 17 full-acceptance gates remain HOLD and
the default runtime remains separately qualified 3844.

`evidence/source-and-363-v1` preserves successful source/build and six actual
suite reports. Failed baseline and intermediate attempts keep their actual
statuses in the complete original-archive publication.
