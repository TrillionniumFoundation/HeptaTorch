# No-grad MaxPool forward route

This component changes one HIA function, `pool2d`. The separately built 933-function successor passed the complete original spatial matrix: 344 Torch reference cases, 347 actual native sessions, and an independent replay of all 62,064 assertions. The later 938-function pool-plus-empty-SavedTensor image has a separate cold-build identity and has no numerical qualification assigned by this component.

## The defect and change

The old no-grad branch selected the existing explicit-input forward helper only for average pooling (mode 23). No-grad maximum pooling (mode 24) fell through to `pool_point`, which obtains its source and operation from saved AD fields. A no-grad result correctly has no such saved graph fields. The six affected public calls therefore returned status 1.

The existing `pool_point_forward` already handles the supported average and maximum modes using explicit input and mode arguments. The change removes the three AvgPool-only SSA definitions and makes the original output-`requires_grad == 0` predicate choose that helper for both modes. It leaves the grad branch and its arguments intact.

The complete original mode guard rejects every mode other than 23 and 24 before block b39. An independent parser checked all 45 blocks and the mode SSA edges: b2 and its accepted edge b4 dominate b39, and the mode at b39 is the original function argument. The include flag guard, dtype, shape, geometry, allocation, record, and backward paths remain byte-for-byte unchanged. In particular, the repair does not change acceptance of `include=True`.

`project.py` requires the complete pinned parent body and both existing forward helper bodies. It verifies the full aggregate inverse, identical signatures, and all other function bodies. On the original parent, all 932 other bodies remain identical.

## Actual original-matrix result

The original failed cases were 0048, 0050, 0052, 0066, 0068, and 0070. All use F32 no-grad maximum pooling with input shape [1,2,5,6], kernel [3,2], stride [2,1], and include=True. They cover contiguous, stepped, and transposed inputs. Padding [0,0] produces [1,2,2,5]; padding [1,1] produces [1,2,3,7].

For every case, the complete recorded request prefix through the pooling operation is identical before and after the repair. The response status changes from 1 to 0. Both public output reads, including the read after input release, exactly match the freshly executed Torch output bytes. The new and old individual Torch reference case files are also identical.

The complete original matrix retained 186 autograd cases and 258 gradient tensors; 28 additional protocol controls; three successful and nine failed FE transactions; and three actual allocation-failure recoveries. The observation contains 11,603 frames, 3,535 Owner snapshots, and 24 mapping snapshots. Strict reference custody independently checks all original eleven conditions, the official wheel and installed members, actual mapped Torch code, process intent, and environment transition.

A fresh process then reapplied the unchanged original `qualify` function to all raw captures. That reader executed no native image, Torch, or compiler. Its report is `PASS_ORIGINAL_SPATIAL_PHYSICAL_READBACK`.

## Identities

| Role | SHA-256 |
| --- | --- |
| Original 933 aggregate | 54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10 |
| Repaired 933 aggregate | ab151c0b93e6a9ef5ecab15ee1426be2f684994a0a61eb6d65aa5890e0fb75a7 |
| Repaired 933 native image | a4d5d8528447891f04701e5e829cbf5386530c7d4bc11482a7548394eef4ceca |
| Actual native report | 93e124f6174294763977342b6b0e686d0d30ee712dba8f5e9025aafb43657a1e |
| Independent physical replay | 68f521759db3d374b2aa07518306f076830f767467ec7cdd92b233775eef7a49 |
| Original complete pool2d body | b9f1a485edf24dbd42e70d02340d8fc06d662e99241425396ae86386a11fed05 |
| Repaired complete pool2d body | e2c19eeb42c390a7998ffecf2a394f4fc1b79aa86b3ce9806240a9b30de50e5f |
| Empty/SavedTensor 938 parent | 3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9 |
| Pool-plus-empty 938 aggregate | 91dce0e4a48e4a244e16d9bd249ba90439bae43f722e72bfbe2b05d1af8f7601 |
| Pool-plus-empty 938 native image | a5d8c2c0492d9f976eda2119d87efd5f527ce826b96c30eec7cc1d2eac386381 |

Both builds cold-compiled 17 objects and performed 18 actual compiler/linker processes, without object reuse. The 938 projection changes only pool2d and restores the complete 3508 parent by inverse; all 937 other bodies and original unit boundaries remain identical. Its numerical status is NOT_RUN_ON_COMBINED_IMAGE.

## Evidence and retained failures

The recorded workspace root is `/home/qq/heptatorch-cbbf7222-20261208`. The actual 933 build and source proof are in `spatial-nograd-maxpool-v1`; the successful original-matrix capture and fresh replay are in `spatial-nograd-maxpool-v3`; and the separate 938 build is in `pool2d-empty-saved-integration-v1`.

The first successor runner was outside its required repository role. Strict supervisor custody rejected it after Torch reference capture and before any native session. Its complete FAIL record is retained. The corrected runner lives in an independent repository at `tests/spatial_forward/run.py`; only its explicit build-admission function changes. The original reference, main loop, qualifier, cases, observers, and custody implementation remain unchanged.

A separate copy request returned an unknown launch outcome. The runtime's formal retirement operation fenced future execution of that original identity while retaining historical outcome unknown. The successful copy used a fresh identity and directory. This management event is retained and is not reported as a numerical failure or success.

`validation/read_route_evidence.py` independently reads the pinned source bodies, full aggregate inverse, CFG/mode flow, original and successor six-case physical requests/responses, and the corresponding freshly recorded Torch bytes. It performs no numerical execution. The publication manifest records complete source and report files, full original build records, and a separate census of the retained raw capture. These records do not grant full-project, canonical, or cross-image qualification.
