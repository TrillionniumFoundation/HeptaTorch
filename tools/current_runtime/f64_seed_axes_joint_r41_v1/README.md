# F64 physical high-axis seed source increment

This scope reproduces one whole existing function change and three complete helpers in the existing f64_bcast_union_r38_v1 unit. The complete source has 3,966 functions, 42 units and 32,300 actual external calls; all fourteen compiler/linker limits stay unchanged. The 13 client modules and all 934 existing whole-function owner moves are unchanged.

The basis is the exact 60-file source emitted by tools/current_runtime/f64_saved_error_compat_r40_v1 at commit 51f7b7e76217df56d9cab08e1685d29291b5fe09. Every basis file is checked against the complete published parent INPUTS.json, copied here without modification. The transform changes exactly runtime.hepta, manifest.json and the f64_bcast_union_r38_v1 unit. It recomputes all external declarations and checks every complete output byte. Both directions enforce all source constraints and perform a full in-memory 60-file inverse.

Use an absolute fresh output path and unoptimized Python:
    python3 -I -S -B apply.py --basis /absolute/parent60 --output /absolute/seed60 --inputs-sha256 INPUTS_SHA256
    python3 -I -S -B apply.py --basis /absolute/seed60 --output /absolute/restored60 --inputs-sha256 INPUTS_SHA256 --reverse

The public entry starts both transform directions, the unchanged complete cold controller (42 native compiles plus one native link), the original fourteen high-axis observations, and all 108 frozen parent controls:
    python3 -I -S -B run.py --repository /absolute/repository --basis-source /absolute/parent60 --output /absolute/new-run --compiler /absolute/stack-module-compiler --linker /absolute/stack-linker-session --inputs-sha256 INPUTS_SHA256

Use the repository containing the unchanged parent control scope, the original rankn_seed_axes_r41_v1 reference/runner and rankn_f64_regression_r41_v1 reduce observer, and the published rankn_f64_complex_joint_r40_v1 cold-support files. Complete byte pins for these dependencies are checked. The expected image is 8708dddb1794d0d55bb8c3d5142e8f10a15197196783f5c7c64b9dbc790ec592, and every one of the 42 compiled objects must match its recorded qualified product.

No numerical observer, expected value, lifetime predicate, owner-table check, reference or wire-replay predicate is changed. The high-axis observer uses the same complete fourteen actual-Torch observations. Parent controls retain nonleaf and computed external seeds, SavedVersion/error effects, full84 descriptor words/all8 tables where originally required, and transaction controls.

The full recorded 192 + 2130 numerical + 14 protocol regression report for this exact image/runtime/manifest is included separately. This thin public wrapper verifies that complete report's identity and same-image binding; it does not claim to rerun that old regression. The public wrapper freshly runs the 122 controls and cold43. Original35, all17 gates, default promotion and a full PyTorch rewrite are not claimed.

The frozen prior failure and baseline14 records remain in recorded/. SOURCE_PROOF.json.gz.b64 expands to the complete original source proof, with its unpacked identity in SOURCE_PROOF_PIN.json. Historical qualification is labelled separately from actual public execution. The public execution report and phase request/terminal/full stream files are written under the requested output directory.
