# Complete Complex32-input population on the joint HIA image

Both original clients pass all 257 Complex32 input cases on native 9cc20272f62172dd6ab82998dc2fcb7b711bc39b78ae47726a1aecd70c5b60d3. Canonical completed in 677.645534 seconds and matching in 803.676184 seconds, under the original 1200-second/4-GiB envelope with complete original Owner inspection and replay.

ROOT_REVIEW.json is an independent full-reference recount. It reads all 3043 frozen plan cases and all 3043 reference observations, selects every original complex32-input case, reruns the byte-preserving strict comparer and verifies the complete per-case difference records, five Owner/replay batches and ten native children per client. Both full observation files are byte-identical.

COMPLETE_CURRENT_POPULATION.tar.xz contains the complete original reports, observations, differences, case/Owner evidence, requests and recount source. EVIDENCE_INDEX.json pins every member and the retained complete native transport locations. The previous/ directory retains both earlier full source populations (159/257 and 253/257 per client), complete failures and an independent exact recount.

The controller in ../../tools/current_runtime/complex32_joint_population_r47_v1/RUN.py is byte-identical to the earlier complete population controller. Original selection/order, 128-case batch boundaries, strict warning/exception/value comparison, only-native-child rule and direct 4-GiB cgroup observation remain unchanged. No failed case was removed.

The complete portable source is ../../runtime/complex32_native_r47. Full SOURCE and all 3043 acceptance retain separate image-bound records.
