# b8c3: two strict cold builds and complete source lineage

This increment supplies a new physical build pair and full current-source lineage for the already tested b8c3 candidate. It does not modify HIA bodies, the default image, the original 33 source gates, the original 35 numerical groups, or their acceptance flags.

## Exact scope and outcome

The candidate runtime is 11,903,854 bytes, SHA256 36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5. It has 3,748 projected functions and 31 source units. The native image remains 13,815,808 bytes, SHA256 b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933.

The previous successful build a43d56f4... used manifest c0cb7c6c..., which omitted the new image and unit04 object expectations. That build remains unchanged. The original strict reader requires both expectations in the manifest consumed by the producer, so it cannot be retrospectively relabelled as one side of this pair.

The new manifest 909931b2fcb111a87ceabab1b7dce4b19f1101d629e1d751e9dc15db5a1bfdc5 adds exactly two fields: expected_native_sha256 and the expected_object_sha256 for scan3920v1_04. Removing those fields restores every byte of the original manifest. Every runtime/unit source byte, both native tools, the builder, the stack inspector, and all 14 native resource limits remain exact.

Actual results:

* Check-only: exit 0, SOURCE_CHECKED_NATIVE_NOT_RUN, 3,748 functions and 31 units.
* First new cold: 32 compiler/linker processes, PASS_NATIVE_BUILD_ONLY; build.json is 48,526 bytes / a661181f1b2ca7a8700e4b4997e997d9ad25e34275b348c480fa18929cb4af38.
* Second new cold: 32 compiler/linker processes, PASS_NATIVE_BUILD_ONLY; build.json is 48,531 bytes / 0d01b438ebc99d4a0e464b9d0fcbbe8da4af16209656843ca3b67c443bb251a9.
* Two-build controller: exit 0, 273.745613734 seconds. No object reuse.
* Unchanged original strict reader: exit 0, all original predicates passed for both new builds. All 66 product pairs have identical full bytes and modes, with distinct physical file identities.
* Whole-source proof: exit 0, complete 36e91 -> d666 -> 0613 -> canonical800 forward/inverse checks, with all 31 complete unit transformations replayed.

The 66 products are all 31 unit source/object pairs, runtime.hepta, manifest.json, link.request.bin, and heptatorch. The original NG direct-pair entry uses this population. The older generic successor profile uses a different frozen partitioner and is not the actual 31-unit NG entry.

## Reader and source provenance

The original NG strict reader is unchanged: qualification.py is 7,806 bytes / e1369043489fad5aca8a6291f24187f564e4571774eb33b378df022587315dba. Its sole previously established difference from the original f4be6d41... reader is the image16 linker literal; the entire admit_build function remains exact. Both complete producer input sets, all compiler/linker EOFs and exits, full objects, link requests, ELF bytes, and recomputed stack demands were checked.

Relative to 0613, the current source changes graph_collect_since, shape_alias, to_command, and typedclone2711_previous_tensor_row_release, and appends f64reshape_alias_v1. The only affected units are 04, 26, and 27. Relative to canonical800, the actual current classification is 135 changed, 665 unchanged, and 2,948 added functions. graph_collect_since and shape_alias account for the two newly changed canonical functions; the previous 133/667 classification is not reused.

The new canonical transition changes only the exact source SHA and byte-length literals. Its complete create and restore bodies are unchanged. Its inverse restores the full prior bea53bfd... transition file. The source-only profile is separately derived from the actual new pair profile and records the newly executed complete source inverse.

The full source inverse is lineage evidence. It does not discharge the owner domains or any of the original33 gate predicates.

## Primary records

* manifest-inverse.json: exact two-field manifest inverse and fixed limits.
* receipts/native-first and receipts/native-second: complete commands, stdout, stderr, and terminals.
* native-first and native-second: both full actual cold outputs and original build.json files.
* pair-admission/report.json: original strict reader and complete 66-pair comparison.
* source-inverse/report.json: fresh complete current-source proof and physical input identities.
* source-inverse/inputs: complete copied canonical/source/body/old-unit/transition inputs.
* source-inverse/source-transition.json, delta.hepta, and canonical800-inverse.json: complete current-source transition.
* observations: full tool observations, including the initial Git-source staging newline error and its exact corrected staging. The initial files were retained and never executed.
* git-source-v2: exact fetched Git bytes. git-source contains the retained initial staging attempt with one extra terminal newline per file.

All outputs are in an exclusive persistent workspace directory. The earlier clone-release and reshape failures and the earlier successful a43d build remain in their already published increments. Nothing here rewrites those original records.

## Remaining gates

source33_qualified, owner_domains_qualified, original35_qualified, numerical_qualification_transferred, and full_pytorch_rewrite_complete remain false. This increment performs no native numerical or Torch execution. It adds no numerical credit to the already published 168 functional cases or the independent 90-session functional facade comparison.

The next step is a new actual source33 preparation bound to this pair and this full source inverse, with all 206 original observer bytes and the current command/owner/Half prerequisites. The prior 28 PASS / 5 FAIL report for 0613 remains historical evidence.

## Recover the retained originals

The complete archive contains 439 originals / 258,346,006 bytes. Its USTAR stream is 258,662,400 bytes / 01eebf2bf55dde611d6d67ef58812e1760fc7461e0264fb3d4460994da7bb649. The gzip is 44,477,785 bytes / 27eacd2991eb2a4e7da374554df61d4c062edcd3c08fce89d02fe1b86f4c887d, carried by 371 independently checked base64 parts.

From this directory, restore to a new directory:

    python3 -I -S -B restore.py --output /new/empty/path --report /new/restore-report.json

To validate every member without a second expanded copy:

    python3 -I -S -B restore.py --verify-only --report /new/verify-report.json

An optional --compare-root path performs full byte/mode comparisons against an existing original tree. An optional --compressed file uses an existing complete gzip, while still verifying all declared raw and encoded part commitments. Neither mode executes the native image or grants original33/original35 qualification.

Original receipts retain the true producer paths and physical observations. A restored file has a new physical identity; byte recovery does not imply that the old process was rerun. The loose Python source files retain their original execution context and absolute source locations in the recorded commands.
