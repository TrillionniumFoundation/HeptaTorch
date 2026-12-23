# Complete joint-v6 public-run qualification snapshot

The published source and runner remain bound to INPUTS.json SHA256 `2302063c57cb7c191bc815fa73ecbceff1826baf17a0d33a578c0b6119cd98f0`. This appendix retains the complete new public-run snapshot, excluding only the three already published evidence directories. It restores **15,374 files / 532,036,643 bytes** from 675 base64 parts and exact, separately published evidence dependencies. Identical content bytes are deduplicated; each restored member is an independent regular file with its recorded mode.

The actual source run cold-compiled 42 units and linked once, then passed all 192 focused cases and the unchanged original 2130 numerical plus 14 protocol controls. Original session count 2134 and numerical field count 358756 remain unchanged. This archive is an evidence restoration, not another native execution or Torch run.

## Restore on a fresh checkout

Use an isolated CPython interpreter and absolute paths. Create a new empty parent directory `/absolute/evidence`, then restore the three frozen dependencies into absent child directories:

```sh
python3 -I -S -B /absolute/repository/tools/current_runtime/f64_rankn_numeric32_r40_v1/restore_evidence.py --output /absolute/evidence/numeric --inputs-sha256 29980eb475f5a23624e26e7aac8c0dab16a3d6eca61cfa0df4b9a857a1cc6ea6
python3 -I -S -B /absolute/repository/tools/current_runtime/complex_rankn_alias64_r40_v1/restore_evidence.py --output /absolute/evidence/alias --inputs-sha256 6c46f6402ffce93c6724844c18d749f5b6aebc8bbc79d386e1c2f1e60a9aa700
python3 -I -S -B /absolute/repository/tools/current_runtime/complex_fill_capacity72_r40_v1/restore_evidence.py --output /absolute/evidence/fill72 --inputs-sha256 febafb8ace050f056e0c0538937daf773457eb7c0613fa9bc3bd3bdcad7dfca3
python3 -I -S -B /absolute/repository/tools/current_runtime/rankn_f64_complex_joint_r40_v1/restore_qualification.py --evidence /absolute/evidence --output /absolute/qualification-snapshot --inputs-sha256 134f1d4600e760a9cd66b7d099d2a65376ce28dbe8d593652963ab2e2092dec9
```

The final output directory must not exist. An existing complete public run's `evidence` directory can be reused directly. The restorer validates the complete archive, member manifest, every content dependency, every restored file, full membership and stable input/output physical fields. Recreated files keep their content and permission modes; the original host's inode and timestamp identities are historical evidence rather than recreated identities.

## Actual restoration and complete contents

The actual restoration completed with status `PASS_COMPLETE_PUBLIC_RUN_SNAPSHOT_RESTORED`, terminal exit code 0, durable complete stdout and stderr. `qualification/RESTORE_REPORT.json` preserves its exact report, and `qualification/RESTORE_PROCESS.json` preserves the complete command, supervisor state and logs. `qualification/PUBLIC_RUN_PROCESS.json` preserves the original outer run's complete command, terminal state and logs. All phase and native wire files are inside the snapshot.

The restored snapshot includes the restored public source and its source-basis work, complete 42-object cold build and link inputs/outputs, original build reports, focused native requests/responses and replay evidence, all original2130/14 inputs/results/wire evidence, top-level reports and the recorded archive-attempt history. The failed initial archive attempt and the complete forward/inverse code correction are retained. No original input, reference value, numerical comparison, lifetime assertion or original 14 toolchain limit was changed.

The manifest SHA256 is `890eda8405914777576d833f6429a826ba67a2c060e5585c45ba52dae59dc086`. Its 15374 members contain 2691 archived unique contents and references to 6008 distinct published dependency contents; 12558 restored members reuse those already published bytes. This is content deduplication and retains all member paths.

## Qualification boundary

This archive records the fixed **joint-v6** source/image. The separate newly added independent16 probe still has **8 semantic passes and 8 failures** on v6, with all 16 lifetime and wire-replay checks passing. Its four failing categories at ranks5/64 are released parent, strided seed, grad=None reset, and saved-version/self-multiplication. Their exact report remains bound in `QUALIFICATION.json` and the source README. Later runtime work requires its own cold build and unchanged regressions.

No default runtime promotion, complete original35 admission, all17-gate closure, or full PyTorch rewrite completion is claimed here. Full source-run reproduction is documented in the source README.
