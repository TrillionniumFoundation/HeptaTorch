# Strict dtype preserve-layout reference successor

This package corrects the geometry model used by the existing dtype168 reference and native gate. It changes no production HIA function, no frontend module, and no Owner support byte.

## Actual failure retained

The original run `51627470103`, job `159578245088`, completed its SOURCE checks and all three cold images. Its fixed Torch child retained 21 successful calls and then failed the unchanged strict geometry assertion for `dtype-float32-overlap-to-bool`.

The input has shape `[2, 3]`, strides `[1, 1]`, offset `1`, and five storage elements. The actual Bool result has strides `[1, 2]`, offset zero, and six storage bytes. The original model grouped gapped, broadcast and overlapping inputs together and expected continuous strides `[3, 1]`.

The original failed child report and complete before/result files are immutable dependencies. SOURCE regression explicitly requires that the original model still rejects the retained 22nd observation with the original geometry error. The original failure is not rewritten or promoted to a passing168 result. Both public native candidates were unexecuted in that original run.

## Existing HIA layout

`current-hia-layout-evidence.json` retains twelve complete functions, their identities and offsets in the canonical91b7 aggregate. The existing cast path is:

`rankn_to_copy_layout → rankn_clone_common_layout → rankn_clone_common_reorder → rankn_clone_common_permutation → rankn_clone_common_compare`.

The dense path preserves existing strides. On the non-dense path, zero strides leave the relative order ambiguous; otherwise strides sort in ascending order, with the existing dimension-size tie rule. For the failing input, that rule places axis0 before axis1 and the original stride writer yields `[1, 2]`. There is no observed reason to change this HIA code.

The complete fixed `TensorConversions.cpp` is retained and shows the preserve-format call to `infer_dense_strides`. The full fixed `ExpandUtils.cpp` and `TensorIterator.cpp` were unavailable in this review. This package therefore makes no claim of full upstream source equivalence. Its corrected model is a bounded candidate that must complete the unchanged actual168 reference.

## Exact model and populations

Only the complete `expected_output_geometry` region in the case module is replaced, with two layout helpers added. No fixture, byte pattern, target dtype, public route, domain predicate or case ordering changes.

| Population | Count |
| --- | ---: |
| Source fixtures | 42 |
| Actual calls per reference or native candidate | 168 |
| Same dtype identity calls | 42 |
| Cross dtype calls | 126 |
| Portable numeric-domain cases | 166 |
| Retained unqualified float-to-I64 cases | 2 |
| Corrected overlap geometry expectations | 12 |
| Unchanged geometry expectations | 156 |

The corrected model preserves dense, singleton and empty strides; non-dense strides use the retained tie-order policy. Same dtype continues to preserve the complete source geometry, including offset and underlying storage extent. The original reference `check_case` function is byte-for-byte unchanged. It still compares the complete geometry and requires unchanged input, exact Python identity or independent storage, and the original version checks. Non-finite or out-of-range float-to-I64 observations retain their explicit lack of portable numeric qualification.

## Executable SOURCE regression

The new reference bootstrap loads the pinned SOURCE regression and includes its complete result in the existing SOURCE stdout. It executes:

- All168 original plans, comparing the old and corrected complete geometry and requiring exactly twelve changes.
- Thirteen explicit layout boundaries for stride ties, zero strides, dense permutations, rank64 singleton strides and empty inputs.
- Both old and corrected strict assertions on the 21 retained successful actual observations.
- The original rejection and corrected strict assertion on the complete retained 22nd observation.
- Six mutations of the live geometry code, each required to reach an actual refusal.

These are SOURCE controls and replay of already retained observations. They do not execute Torch or HIA, and they cannot grant native qualification. Their actual CPython outcome is pending until the new workflow runs.

## Reference and native binding

The reference keeps the original168 calls, one supervised600-second private child, fixed Torch build, BASE3 environment policy, explicit private cache, all process identity checks and all full stopped-process reads. The original `check_case`, `observe_to`, `child`, `run_one`, `verify_observation_files`, `family_report`, `run` and `read_complete_reference` function bodies are unchanged.

The native successor changes its namespace and only the three dtype case/reference/input pins. All fifteen complete native functions are unchanged, including actual wire, full Owner observations, exact reference binding, public identity checks and stopped replay. Each candidate still requires168 calls,925 declared calls,926 complete frames and1851 Owner observations.

The canonical Bool correction and metadata Owner support remain pinned to the existing core input `459524f14b1990f97de1dcc1428c41c322a345f5`. Its canonical aggregate remains `91b7f6b1e1ea7b0954983ea5cb8d7efcd5fddc7a`; Owner support remains `4d470df15d2276783455ff8dea48e2d51d3073fd`.

## Actual workflow

The independent workflow is `.github/workflows/hia-dtype-preserve-layout-native.yml`. Its parent is the complete frozen metadata Owner caller01c5. The parent input and four parent programs are included as immutable preimages; the old metadata workflow YAML is not part of this publication.

The successor contract first executes the whole original parent contract against its exact original input, then checks the complete new binding. It preserves all original320 runtime files and adds18 fixed files. The new complete closure contains338 current runtime files,33,964,945 bytes,158 current Python programs and one retained Python program. The current checkout selects340 exact paths, and the retained checkout preserves its original68 paths.

The workflow compiles every fixed Python body before importing the controller or support code. Its entire main stage sequence remains unchanged: full recovery, core/reference SOURCE, public SOURCE, native-entry SOURCE, private-cache SOURCE, three cold images, one private reference preparation, the complete168 reference, then both candidate native gates and full stopped reads. CandidateB still runs after a candidateA failure whenever the prerequisite reference has passed.

All original600/2040/330/120-second limits, all builder limits, the64MiB per-file and Owner bounds, the1GiB complete cold-output bound, and the single2MiB console budget remain unchanged. All435 console roles and complete failure artifacts remain retained.

## Verification and qualification

The author completed immutable POST/whole-GET readback, complete forward/inverse literal replay,414 caller-binding checks, and whole identity verification of all338 runtime files. These hosted checks are not CPython, Torch, cold-build or HIA execution.

The new SOURCE, complete fixed Torch168, and both HIA native168 results remain pending. No earlier SOURCE, cold-build or limited observed prefix is substituted for those required new results.
