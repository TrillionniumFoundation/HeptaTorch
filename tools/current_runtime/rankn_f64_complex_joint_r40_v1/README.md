# Joint rank-N F64 and complex runtime (round 40)

This directory reconstructs the exact joint-v6 HIA runtime from the published
f64_rankn_numeric32_r40_v1 source recipe. Six complete functions change. Three
complete functions move between existing units. All other 3,944 function bodies
and all signatures remain unchanged. Complete old/new frontend modules preserve
the reversible _rankn.py and _tensor.py composition. The source census is
3,950 functions, 42 units, and 32,767 source and ELF external calls. The original
14 toolchain limits remain fixed; there is one external-call slot remaining.

The public entry restores every source byte, runs the unchanged joint cold
controller (42 compiler processes plus one linker), restores the three published
evidence packages, and executes all original 32+8/64/16/72 focused cases plus
the original 2,130 numerical cases and 14 protocol controls. Focused observers,
fixtures, comparators, complete wire replay, expected fields, and original
regression semantics are retained. The original2130 helper's only CLI correction
is preserved with the complete failed attempt and reversible source delta.

## Reproduce

Use an absolute checked-out repository path, an absent output path, the published
INPUTS.json SHA-256, and the pinned native compiler/linker. Python must run
unoptimized with -I -S -B. No installed Python numerical runtime is used by this
entry. Preserved actual PyTorch captures are the frozen references; this recipe
does not claim to execute PyTorch again.

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_complex_joint_r40_v1/run.py \
  --repository /absolute/HeptaTorch \
  --output /absolute/new-joint-run \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --inputs-sha256 <published-INPUTS.json-sha256>
```

The compiler must hash to
b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f.
The linker must hash to
63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68.

restore.py accepts --repository, --output, and --inputs-sha256 for source-only
restoration. It validates all parent inputs, six complete function changes and
their aggregate inverse, complete owner placement, original support units,
all 13 frontend modules, source membership, signatures, dependency DAG, and the
original limits. It emits 60 exact source/frontend/helper files plus its report.
run.py emits candidate/, cold-qualification-v1/, evidence/, focused/,
original2130/, phase requests/streams/terminal records, and report.json.

The fixed dependencies are f64_rankn_numeric32_r40_v1,
complex_rankn_alias64_r40_v1, and complex_fill_capacity72_r40_v1 plus the
numeric source recipe's own published dependencies. All 570 dependency paths and
complete byte/SHA-256 pins are recorded in INPUTS.json. No host workspace path is
needed for reproduction; old absolute paths occur only in preserved historical
records and are explicitly rebound by the public entry.

The complete over-budget joint-v5-v2 source candidate and its controller/request/
report are retained in history/joint-v5-v2 as deterministic gzip/base64 tar parts
with a complete member index. The restored numeric/complex evidence archives
retain all their earlier baseline failures, complete actual-reference captures,
and full native/replay streams.

## Scope and known remaining failures

These are explicit fixed populations on one native image. This directory does
not promote the default runtime and does not assert that all 17 full-rewrite
gates, untested operators/dtypes/devices, or the full PyTorch rewrite are complete.
The original35/F64 admission work is tracked separately.

An additional independent16 population on this joint-v6 image completed with
8 semantic passes and 8 semantic failures; all 16 lifetime and full wire replay
checks passed. The remaining rank-5/rank-64 cases concern released_parent
(parent.release status9), strided_seed (backward status2), reset_grad_none
(opcode92 status7), and saved_version (opcode2 status7). The original unchanged
report is retained in history/independent16-joint-v6-report.json, 22,218 bytes,
SHA-256 0aa234bc11b2107b089defdb7e807ac892ee8b82ec11a194eb67c2a728ed2928.
This publication preserves those failures and the frozen joint-v6 source;
separate v7 work addresses them.

The native image is 14,970,880 bytes with SHA-256
8c624412fcb8d3569bea5393631078f6a2e5f513ea1c7ab6dcd730f87104bc22.
