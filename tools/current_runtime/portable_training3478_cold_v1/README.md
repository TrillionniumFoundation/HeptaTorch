# Portable3478: a separate source-derived fresh-cold consumer

This package creates a new physical build from the complete, fixed 77-file source capsule. Its profile is `SOURCE_DERIVED_FRESH_COLD_3478`.

The unchanged historical 3478 builder and its recursive 2962 physical-parent reader remain in the source capsule. Their old profile is not qualified by this package. The adapter preserves the complete old builder, proves a byte-for-byte inverse of all 21 explicit edits, and preserves all six original helper functions, including the historical `parent_binding` definition. Only the new profile replaces the two calls to that historical gate with full, independently recomputed source admission.

## Current evidence

The production source package is fixed by its complete input lock:
`f977c4066b11736354742a0cc1d2c8b91f4db19f6ec45a240250f073705a4ed5`.

A new physical source materialization, v6, completed successfully after the previous environment lost the v5 directory. Its report is 139,842 bytes, SHA-256 `02ab70a9f73aca50fe1fd53bd1d17fb81ca330f427f62ce05a07ea2c0acde108`. The materializer ran for 101.65 seconds, exited zero, and retained both complete streams. The old v5 report is preserved separately; no old inode or physical path qualification was transferred.

The new read-only source consumer then recomputed the whole original admission against the v6 physical inputs. All 77 input identities, original result fields, ten complete proof reports, generated sources, and the original future-build recipe agreed. That independent replay exited zero in 123.83 seconds. Its complete result is 229,076 bytes, SHA-256 `83854a72cbc08bf3f243ef3e6e33e8e848b48402e9eb931718bb8420430e98d9`.

The source and boundary controls passed 18 positive controls and 46 rejection controls. Receipt and small proof fixtures are explicitly synthetic, with zero represented native processes. The controls include rejection of the actual historical v5 report when presented with new physical source identities. The plan-only CLI also ran successfully and recorded that this cloud filesystem does not meet the initial 21 GiB admission. No compiler, linker, HIA application, or Torch execution occurred in these controls.

Actual fresh-cold and double-cold qualification remain pending a separate authorized execution.

## Preserved gates

- Every byte and mode of the 77 source inputs, all 33 original direct roles, all source ancestors, complete byte inverses, and the original parser/SSA/arity/DAG/signature checks.
- The original dense partition: 30 units, including RNG, all 28 core units, and the complete training Owner.
- Original compose and partition deadlines of 1,200 seconds, cold-native deadline of 1,800 seconds, and each native tool deadline of 120 seconds.
- Original 64-object budget, 32 MiB linker request budget, 16 MiB image budget, full object ABI/stack inspection, and unchanged source/stream/tool/ELF predicates.
- The unchanged complete `f91c93b1...` artifact reader. Each cold has 31 actual compiler/linker processes and 96 complete reproducibility artifacts; build and manifest receipts are checked separately.
- An initial 21 GiB free-space gate, comprising the original 20 GiB floor plus an explicit 1 GiB work reserve. The 20 GiB floor is checked again before and after native tools.
- Full ordered command, cwd, deadline, terminal, stdout, stderr, and EOF readback.
- Complete physical source readback before loading source helpers, full independent partition and support-report recomputation, and whole input identity checks after reading.
- Two separate cold output directories. The original pair checker compares all 96 artifact files byte-for-byte and rejects shared artifact inodes. Both complete bindings are repeated after the pair comparison.

The compiler and linker are retained, whole-byte pinned bootstrap inputs. This package does not claim to rebuild either tool. The newly generated runtime is not executed by a cold build. Original 876, original 35, F64, and any broader numerical qualification remain separate.

## Usage

Use Python with `-I -S -B`. All paths supplied to the consumer are canonical absolute paths.

1. Materialize a **new** source directory with the unchanged source package:

```sh
python3 -I -S -B SOURCE_PACKAGE/materialize.py \
  --expected-lock-sha256 f977c4066b11736354742a0cc1d2c8b91f4db19f6ec45a240250f073705a4ed5 \
  --output NEW_PREPARED
```

2. Hash the complete new `NEW_PREPARED/report.json`. Use that new report hash and the complete cold-consumer `inputs.json` hash below.

```sh
python3 -I -S -B COLD_PACKAGE/build.py \
  --source-package SOURCE_PACKAGE --prepared NEW_PREPARED \
  --expected-source-report-sha256 NEW_REPORT_SHA256 \
  --expected-lock-sha256 939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f \
  --output NEW_PLAN --check-only
```

The plan-only command writes a reviewable command plan and complete builder inverse. It does not execute source admission or native tools. A real build uses the same arguments with a separate fresh output directory and without `--check-only`.

3. Bind one completed cold independently:

```sh
python3 -I -S -B COLD_PACKAGE/binding.py \
  --build NEW_COLD_A --source-package SOURCE_PACKAGE \
  --expected-source-report-sha256 NEW_REPORT_SHA256 \
  --expected-lock-sha256 939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f \
  --output OUTSIDE_COLD_A/binding.json
```

4. After a second independent cold, run the full pair gate:

```sh
python3 -I -S -B COLD_PACKAGE/binding.py \
  --build NEW_COLD_A --second NEW_COLD_B \
  --source-package SOURCE_PACKAGE \
  --expected-source-report-sha256 REPORT_A_SHA256 \
  --expected-second-source-report-sha256 REPORT_B_SHA256 \
  --expected-lock-sha256 939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f \
  --output OUTSIDE_BOTH/pair.json
```

The two cold builds may use the same unchanged new source materialization. Their complete native artifact trees must be distinct, with independent artifact inodes. If separate source materializations are used, supply each actual complete report hash.

## Status boundaries

- `SOURCE_PLAN_ONLY_NATIVE_NOT_STARTED`: inputs and the exact command plan were read; no build.
- `PASS_COMPLETE_PORTABLE3478_SOURCE_REPLAY_ONLY`: full source admission was recomputed against its same, new physical inputs.
- `PASS_SOURCE_DERIVED_FRESH_COLD_BUILD_ONLY`: a new-profile build completed; this alone is not the independent final binding.
- `PASS_COMPLETE_SOURCE_DERIVED3478_COLD_BINDING`: all source, command, physical artifact, Owner, ABI, and stack predicates passed for one fresh cold.
- `PASS_COMPLETE_SOURCE_DERIVED3478_DOUBLE_COLD_ONLY`: the two complete bindings and original 96-file reproducibility gate passed. It adds no numerical or historical-parent qualification.

No process birth-tick or runtime-family observation is inferred from these build receipts.

