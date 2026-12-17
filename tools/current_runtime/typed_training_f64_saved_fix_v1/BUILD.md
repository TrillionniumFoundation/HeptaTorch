# Exact unified3061 source and cold-build entry

This adds executable source and build entry points around the unchanged Saved correction graft in this package. The source gate already observed the complete 10,020,515-byte program with SHA-256 c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393. These new entry points have only the separately recorded source checks until a new cold build is actually run.

The two required complete input programs are unified3056 (9,998,305 bytes, SHA-256 7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397) and the actual2812 correction donor (9,219,023 bytes, SHA-256 768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b). The parent package is a separate explicit argument; all eight original files remain bound by the unchanged inputs-lock.json. All fifteen original repository dependencies and the original image16 build driver are read in full before and after composition.

## Interfaces

The Python source API is:

    compose(parent, expected_parent_sha256, repository, donor, parent_package)

The standalone source entry is:

    python3 -I -S -B tools/current_runtime/typed_training_f64_saved_fix_v1/compose.py \
      --repository REPOSITORY --parent PARENT_3056_AGGREGATE \
      --donor DONOR_2812_AGGREGATE --parent-package FIXED_3056_PACKAGE \
      --output NEW_SOURCE_DIRECTORY

The native entry is:

    python3 -I -S -B tools/current_runtime/typed_training_f64_saved_fix_v1/build.py \
      --repository REPOSITORY --parent PARENT_3056_AGGREGATE \
      --donor DONOR_2812_AGGREGATE --parent-package FIXED_3056_PACKAGE \
      --compiler FIXED_COMPILER --linker-image16 FIXED_IMAGE16_LINKER \
      --output NEW_COLD_BUILD_DIRECTORY

The original positive --timeout option remains unchanged. --source-only replaces both native tool arguments for a source-only build report. The output must be new. The builder runs under the existing complete external process/resource supervisor; this entry does not replace or relax that supervisor.

## Complete driver derivation

build.derive(repository, parent_package) imports the full pinned 5,200-byte unified3056 build wrapper and calls its original derive function. Seven explicit edits specialize its entire effective driver: description, exact parent, two composer invocations, report schema, partition name/prefix, and the before/after identity of the full parent build wrapper. Reversing those edits restores every unified3056 effective byte. Reversing the original parent's complete edits then restores all 6,543 bytes of the original image16 driver.

The original compiler/linker pins, process timeout/EOF handling, complete source partitioning, ABI/stack checks, fresh-object requirements, native source/function equality, final source re-composition, tool rechecks, failure retention and build report writing remain in the complete derived driver. No ELF hash or native unit count is predicted. The full parent build wrapper is also checked unchanged after execution.

compose.py invokes the complete frozen graft and retains its original report, adding only a clearly named wrapper proof. It adds no HIA function edits and does not change the original README, graft, dependency lock, Saved105 expected values or previous failures. The wrapper pins the exact resulting source and captures all new production files. source-lock.json excludes its own recursive hash, while the complete lock itself is read unchanged before/after and recorded in the admission.

## Scope

The small source preflight compiles the actual files and effective driver, executes both help entries, proves both whole-driver inverses, and rejects a wrong parent hash plus one-byte changes to either original driver. It does not read the two aggregates, execute the full composer, run a compiler, run Torch or grant numerical qualification. The existing actual Saved105 result remains its original 73 PASS / 32 FAIL; this wrapper does not reclassify it. The default runtime profile and registry are unchanged.

## Observed checks and interruption

The actual Primary Python invocation imported the new builder, called the complete driver derivation, compiled the effective 7,170-byte driver and wrote its 6,146-byte derivation and 1,451-byte source lock. It returned exit code 0. The full derivation and lock were subsequently reconstructed from their unchanged inputs and matched those actually observed full SHA-256 values byte for byte.

Primary went offline while source-preflight.py was being written. The intended larger preflight, both help commands, three rejection controls, complete source composition and cold build have therefore not been executed in this receipt. The intended preflight is preserved for the next available executor. The earlier successful source gate belongs to the unchanged original graft and is not relabeled as a run of this wrapper.
