# Original 64-unit cold build after the complex-leaf CFG repair

This directory preserves the actual cold compilation and link for source index `0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09`. The source correction was published in commit `964e592505a83fca13d5c51df51680756e8b8296`.

## Actual result

The unchanged original cold controller completed in **288.7341482579941 seconds** under the observed **600-second / 4-GiB** profile. All **64 compiler children and the original linker** exited zero. All 14 original builder limits remain exact; every original child record and the complete product readback are included.

The linked image is **16,756,736 bytes**, SHA-256 `afcab5cdf5c091018a770ae7cbf29ed95c19cbb5d80f2b4ff08253b43b340aea`. The original 16-MiB image limit leaves **20,480 bytes**. The maximum stack path is **459,408 bytes**; the required stack allocation including the original 4,096-byte reserve is **463,504 bytes**.

The complete source has 4,459 functions, 44,324 blocks, 211,195 instructions, 25,193 external calls and the original 64 units. The earlier failed cold build for source `11000d06719f6961d5d699b543d90e2094b69ce25b20a8eb4b3ac58c59302b0c` remains published separately.

## Record layout

- `original-cold/`: complete original report, handoff, request, controller, build record, source binding and all-65 product readback.
- `operator-cold/`: complete original receipt, observed cgroup, launch, request, manager observations and exact stdout/stderr.
- `controls-v1/`, `source-layer-v1/`, `operator/`: the 14 exact frozen controls, including the full before/after control inverse.
- `ROOT_REVIEW.json` and `ROOT_CONTROL_REVIEW.json`: independent root review of original record identities, 64 product/source bindings, observed execution and exact control edits.

Original records are stored as their original bytes, including nanosecond timestamps and integer fields. The manifest identifies every included file.

**Qualification: cold build and link.** Native semantic regression for this image remains a separate gate. This record does not transfer results from other images or admit the subsequent integral-gradient/client-diagnostics source combination. Binary products and the complete historical workspace remain at the pinned paths documented in the original records; see `ARCHIVE_SCOPE.json`.
