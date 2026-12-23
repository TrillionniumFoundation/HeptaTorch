# Joint native F64 gradient-mode and layout repair

This source increment composes nine complete HIA function repairs on the qualified R42 no-grad source. Low-rank F64 arithmetic now respects native gradient mode, low-rank `x * x` reaches the existing binary DAG, and high-rank self-multiplication uses the checked output-layout, strided-seed and retained-root paths.

The fixed low-rank population improves from **50/100 to 100/100** on a freshly rebuilt candidate. It covers ten operations, ranks zero through four, and enabled/disabled gradient recording. Expected values and first derivatives are exact rational dyadics. Every numerical operation, allocation and backward computation executes in HIA; the Python client dispatches native commands.

## Native changes

| Function | Effect |
| --- | --- |
| `f64binary_broadcast_forward_v1` | After validated computation, return an untracked result when native gradient mode is disabled. |
| `ranknf64legacy3_previous_unary` | Apply the same native-mode rule to low-rank unary arithmetic. |
| `r41_selfmul_parent` | Restrict the high-rank specialization to rank greater than four. |
| `r41_selfmul_forward` | Select the checked F64 binary output layout before writing values. |
| `r41_selfmul_fill` | Store results through the existing logical-index/layout-aware helper. |
| `r41_selfmul_valid` | Validate non-overlapping dense layouts under existing ownership and version rules. |
| `r41_selfmul_backward` | Admit checked physical strided seeds and update contribution versions before leaf/view propagation. |
| `r41_selfmul_capture` | Capture the same validated external-seed path. |
| `to_strided_view` | Preserve the constructor's retained-root identifier. |

The aggregate contains **3,965 functions**, with **3,956 complete bodies unchanged**, in **42 units**. The instruction count changes by one. Original signatures, effects, function order, module dependency graph and all fourteen toolchain limits are preserved. The linker uses **32,089 external calls**, leaving 679 under the original 32,768 limit.

## Fresh qualification

All results below were executed again after the temporary execution environment restarted. The source hash and independently cold-built native hash match the earlier composition exactly. The committed evidence contains new observations; no lost historical trace was reconstructed.

| Population | Result on this image | Observation |
| --- | ---: | --- |
| Low-rank F64 arithmetic | 100/100 | Exact values, gradients, metadata, mode restoration, release and mutation independence. |
| Complete low-rank wire replay | 100/100 sessions | All 7,010 request/response frames are byte-identical. |
| Negative and atomic rollback controls | 12/12 | 365 frames; refusal state and subsequent allocation agree with the baseline. |
| Existing Python gradient-mode suite | 34/34 | Native execution and frontend/control tests. |
| Existing Python gradient-assignment suite | 35/35 | Original suite, explicit native image. |
| Original F64 arithmetic diagnostics | 3/3 | Original diagnostic expectations retained. |
| Existing high-rank no-grad self-multiply | 20/20 | Full lifetime checks and raw replay. |
| Existing retained-gradient state | 16/16 | Full lifetime checks and raw replay. |
| Frozen actual-PyTorch backward-error population | 16/16 | All 32 genuine error events, lifetime and replay checks retained. |

Rational checks and frozen actual-PyTorch comparisons provide semantic oracles. Wire replay verifies deterministic transport and state evolution; it is not another numerical oracle. The two unittest totals include frontend/control cases and must not be represented as 69 independent native numerical cases.

This increment does not promote the default runtime. Distinct-input high-rank multiplication, live-client tracked-view/sibling integration, the complete original 35-group gate, and the seventeen full-project acceptance contracts have separate outstanding work. Qualification from other native images is not inherited.

The pinned public `reproduce.py` entry also passed a second complete source/cold-build/100-case/replay/12-control invocation. It keeps the separately executed legacy suites distinct. Its report is in [evidence/public-entry.json](evidence/public-entry.json).

## Exact products

| Product | SHA-256 |
| --- | --- |
| R42 basis runtime | `b3e409cb0691f421e731c0313581e3d2a3fab5aa30f3fdaa793ffb4f0a161597` |
| R42 basis manifest | `c46c16eddf03809cbf6c947ea877191bb8dfa2d31a99eee21a2c1f2fecaa08e8` |
| Joint runtime | `ce67640feb156c07eff9fa85cb387e7367a8db0b065df88599df9a1f2ee8f05f` |
| Cold native image | `3cd48766af971c6496119759c8ed270dd2589ac7ae01dfc8696fe5d5c0abec9e` |
| Compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Linker | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

## Reproduce

Restore the pinned basis using the [R42 no-grad entry](../rankn_selfmul_nograd_r42_v1/README.md). Its `build/r42-nograd-source` is the basis expected below. Keep the baseline's exact paired thirteen-module client for older high-rank populations; the new low-rank tests use the live fourteen-module client at this commit.

Use absolute, absent, disjoint output directories and the compiler/linker pinned above:

```sh
python3 -I -S -B tools/current_runtime/f64_semantics_joint_r43_v1/apply.py \
  --basis "$HT_R42_SOURCE" --output "$HT_R43_SOURCE"

python3 -I -S -B "$HT_R43_SOURCE/tools/current_runtime/build.py" \
  --manifest "$HT_R43_SOURCE/tools/current_runtime/source/manifest.json" \
  --source-root "$HT_R43_SOURCE/tools/current_runtime/source" \
  --compiler "$HT_COMPILER" --linker "$HT_LINKER" \
  --output "$HT_R43_NATIVE"

python3 -I -S -B tests/f64_semantics_r43_v1/run.py \
  --client "$PWD/bindings/python" --binary "$HT_R43_NATIVE/heptatorch" \
  --sha256 3cd48766af971c6496119759c8ed270dd2589ac7ae01dfc8696fe5d5c0abec9e \
  --output "$HT_R43_LOWRANK"

python3 -I -S -B tests/f64_semantics_r43_v1/replay.py \
  --client "$PWD/bindings/python" --binary "$HT_R43_NATIVE/heptatorch" \
  --sha256 3cd48766af971c6496119759c8ed270dd2589ac7ae01dfc8696fe5d5c0abec9e \
  --observations "$HT_R43_LOWRANK" --output "$HT_R43_REPLAY"
```

`apply.py` verifies the complete runtime inverse and all 42 unit inverses before emitting 46 source/helper files. Its generated manifest pins the expected native image. The build performs 42 compiler invocations and one link without object reuse.

[QUALIFICATION.json](QUALIFICATION.json) binds source application, build, actual populations and the complete compressed observation archive. [Test documentation](../../../tests/f64_semantics_r43_v1/README.md) describes the fixed matrix and negative controls.

The complete new-population entry accepts the same pinned inputs and runs source, build, the full 100-case matrix, complete replay and all twelve negative controls:

```sh
python3 -I -S -B tools/current_runtime/f64_semantics_joint_r43_v1/reproduce.py \
  --repo "$PWD" --basis "$HT_R42_SOURCE" \
  --compiler "$HT_COMPILER" --linker "$HT_LINKER" \
  --client "$HT_R43_PINNED_CLIENT" --output "$HT_R43_REPRODUCTION"
```

The exact fourteen-module client is preserved under `inputs/live-client` in the observation archive; this allows reproducing this increment after later frontend changes. The entry requires its exact identity.
