# Tensor.contiguous: opcode 145, complete fixed 1,428 cases

The combined 1,313-function source is `95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce`; the actual native image is `2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877`. Its complete aggregate, original 26 objects and separate cold-build evidence are dependencies published in commit `ebc061c21cc9bf9e7f8e6fda808b3b85cc0d0d22`. This package does not copy the combined aggregate.

## Actual results

The fixed Torch reference contains 1,428 cases. All 749 successes, 679 expected protocol refusals, 214 backward observations, 490 same-Tensor returns and 259 copies passed actual native execution (b446) and full pure replay (b46f). All 15 captured fields match, including view/base identity. The complete 36,630 native frames and 87,725 Owner reads were replayed; every worker result and the full physical-file census agree. The independent HIA model (b451) completed all 1,428 cases with zero failures and 33,814 direct-entry frames. The model does not establish OS growth or outer transaction semantics.

The supported method domain is ranks 0 through 4, six enumerated dtypes (F32, bool, int64, float64, float16 and bfloat16), and F32 autograd. Format 0 represents omitted/contiguous, 1 preserve, 2 channels_last, 3 channels_last_3d and 4 explicit None. Preserve succeeds only when the input is already C-contiguous; channels_last_3d is rejected in this rank-limited domain. This evidence does not cover the unrestricted PyTorch API.

## Frozen reference and failure history

All original 13 fields remain exactly unchanged in the independent 15-field reference supplement. The two additional fields, is_view and base_is_none, were measured with the fixed official Torch. The fixture performs actual detach opcode 19 before setting requires-grad and releases its temporary view. The combined source includes the separately verified typed-detach prerequisite.

The old 13-field HIA observer (b239) rejected 490 valid identity returns because its decoder accepted raw 1 but not the existing encoded multiple-reference form. Its complete failure report, original authority, first failing case and Owner remain preserved. The first native attempt (b3fa) completed its initial audit but stopped before case 0 because its counter assumed an allocated descriptor page. Its original one-frame evidence and full failure authority are included.

The v3 fixture creates and releases one ordinary F32 Tensor, then audits it before taking the baseline. These three setup frames per child, 102 in total, contribute zero cases and zero backward observations. The initial Owner and post-setup baseline show only the allocator descriptor-page Storage and kind-6 owner remain, with no live Tensor, Version, Saved or gradient object. The original counter and all case comparisons are unchanged.

## Package and external dependencies

All production programs, complete source/observer inverses, original failure authorities, current authorities and reports are included. The base64 CAS archive restores every selected source, reference and report file with its original hash and POSIX mode. The supplied restore_selected.py was actually executed, and every restored file was compared with the frozen original. It includes all 34 complete worker results from each native/pure run and all 1,428 model case reports and expected records.

Large native transport binaries, compressed Owner snapshots and model frame/Owner files remain on the host and are individually indexed by path, size, hash and mode. Their bytes are not included in this small increment. Runtime, compiler and official-wheel dependencies remain separately pinned. This package is not a complete offline runtime-record bundle.

The actual qualifier freshly rechecked the complete source ancestry, all three combined components, all 26 original compile products, stack/link evidence, and actual source/build process authority before both native execution and replay. Its frozen contract admits one independent cold build; the later separate rebuild does not alter that contract. Packaging did not repeat any reference, source gate, cold build or numerical run.
