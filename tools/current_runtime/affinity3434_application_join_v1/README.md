# Read-only join of three affinity3434 application results

This reader links the completed Native22, explicit-retain349 and normal cat/stack99 applications to one exact shared double-cold build. It never starts a compiler, linker, native image, Torch, HIA VM or previous qualifier. Source-model results and planned counts cannot qualify a profile.

The fixed source is 11,274,792 bytes / 28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718. The original gate contract is 47,589 bytes / 5d2468b6b513979dc6c03d07088b9ca3ec332cd883218a8b0cc491c6d1ea8f11 at publication 7dc9d95d44b0cbf24b24db2b1d40d42a2e878459. No original execution or compile budget changes.

Run after all three applications and before the shared gate custody step:

    python3.12 -I -S -B tools/current_runtime/affinity3434_application_join_v1/join.py \
      --producer-root "$GITHUB_WORKSPACE" \
      --gate-root "$LEGACY3434_AFFINITY_ROOT" \
      --native22-root "$AFFINITY3434_NATIVE22_ROOT" \
      --retained-root "$AFFINITY3434_RETAIN_ROOT" \
      --normal99-root "$AFFINITY3434_NORMAL99_ROOT" \
      --output "$LEGACY3434_AFFINITY_ROOT/application-join"

Each profile root is its outer evidence directory containing staged-repository and application. The five input roots must be distinct and nonoverlapping. The only output is the fresh, non-symlink application-join child of the existing gate root. It must remain outside the producer and all three application roots. Only that new child directory is created; original run, phase, application, qualification, binding and image files remain unchanged throughout the join. The following original custody step may update run.json through its existing behavior. The existing complete gate archive includes the new directory recursively; the original proof emit list and its budgets are unchanged.

The reader pins the three production contracts and their actual staged copies. It reads the shared run.json and all five complete original producer reports, including a recorded custody tail if present. Both source files and both existing images are hashed in complete streams; physical file identity is checked before, during and after reading.

Each actual application/report.json must embed a qualification object equal to the entire qualification/report.json. Qualification must bind the exact raw cold-binding/binding.json. Binding must contain the same whole shared registry, phase reports, source/cold admissions and a/b image paths, identities and physical entities. Staged contract custody is checked across all three receipts. The whole qualifier body is retained. Its numerical14-field checks and EOF checks are not rerun or represented as independently rerun by this reader.

Only a successful, fully linked original qualifier contributes actual counts from complete_comparison. Expected populations are acceptance constraints, not measured results. Missing files carry MISSING/UNKNOWN, null counts and no inferred launch history. Existing attempt flags and failures remain visible. If only some profiles pass, only their verified subset counts are emitted; the all-three total stays null.

Original runtime_qualified=false and full_pytorch_rewrite_complete=false remain false even on bounded success. One profile's failure does not prevent collection of the others.

Every available raw JSON input is copied unchanged under output/received. report.json contains the complete qualifier bodies and continuity evidence. summary.json is a compact schema-tagged record; its exact one-line bytes also go to stdout. It includes each actual app/q/binding file identity, observed status and attempt flags, nullable actual counts and shared image identities. No Owner bytes or whole large reports enter stdout. After the canonical input/output layout has been admitted and the fresh output directory created, results are saved before the nonzero exit for a failed or incomplete join. Invalid invocation or output-layout admission fails without creating or overwriting evidence.

At preparation, no Python, application, Torch or join execution is claimed. Independent source review and workflow integration are separate.
