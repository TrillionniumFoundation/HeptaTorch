# Cumulative F64 and complex rank-N HIA entry

The cumulative R41 entry runs F64 tracked views, gradients and self-multiplication together with complex rank-N construction, aliasing and fill in one native HIA image. The actual complete Make invocation passes all 21 phases, including a fresh 42-unit compilation, the original numerical populations, native lifetime checks, saved-wire replay, a paired-client example and all six launcher controls.

## Build and run

From the repository root, with Python 3.12 available:

```sh
make native-f64-complex-reproduce
python3 build/rankn-f64-complex-r41/python.py build/rankn-f64-complex-r41/example.py
```

The output directory must be absent. Select a fresh directory and an explicit Python interpreter when needed:

```sh
make native-f64-complex-reproduce \
  HT_F64_COMPLEX_OUTPUT="$PWD/build/rankn-f64-complex-next" \
  HT_F64_COMPLEX_PYTHON=/absolute/path/to/python3.12
```

The entry restores the exact compiler and linker from repository inputs. To supply an existing pair, set both `HT_F64_COMPLEX_COMPILER` and `HT_F64_COMPLEX_LINKER` to absolute paths. `HT_F64_COMPLEX_TIMEOUT` sets the per-phase deadline; the default supervisor uses the original native process owner. The generated launcher verifies the complete paired client and native image before running a user script.

## Actual cumulative result

[QUALIFICATION.json](QUALIFICATION.json), the [complete entry report](evidence/complete-entry-recovery-r2.json) and the [actual Make receipt](evidence/complete-entry-recovery-r2-make.json) bind the exact run. Make exited 0 after 196.003 seconds. All 21 phases passed, and all 1,887 accepted input files retained their bytes and nine recorded physical identity fields.

| Same-image population | Passed |
| --- | ---: |
| Original F64 tracked-view cases | 32 / 32 |
| Original multiview cases | 8 / 8 |
| Independent F64 regressions | 16 / 16 |
| Frozen-reference stride-sensitive reduction cases | 6 / 6 |
| External-seed controls | 6 / 6 |
| Self-multiplication and saved-version controls | 16 / 16 |
| Complex construction and refusal controls | 32 / 32 |
| Complex alias controls | 64 / 64 |
| Complex fill controls | 16 / 16 |
| Complex fill-capacity controls | 72 / 72 |
| Original historical numerical cases | 2,130 / 2,130 |
| Original protocol controls | 14 / 14 |
| Paired-client example | 1 / 1 |
| Launcher controls | 6 / 6 |

The complex population contains 184 cases in total. The original fixtures, observers, numerical policies, lifetime predicates and replay checks remain unchanged. Reference data comes from the frozen original collections; this execution does not run Torch again. The historical population compares 358,756 fields and retains 2,134 native sessions, 194,354 frames and 2,114 complete saved-wire replays.

## Source, client and native identity

| Product | Bytes | SHA256 |
| --- | ---: | --- |
| HIA runtime | 13,104,209 | `d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee` |
| Source manifest | 7,992 | `5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0` |
| Native image | 15,028,224 | `6175edbbc16bd9dd038eb7016885ecc0057f894e2bd09616ab198692057f95df` |
| Thirteen-module client index | 1,649 | `749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813` |

The source contains 3,964 functions in 42 compilation units. Six original complex functions change; the other 3,958 complete bodies remain byte-identical. Three unchanged functions move between units to satisfy the original dependency and capacity rules. All fourteen compiler/linker limits remain unchanged. The actual ELF uses 32,764 of 32,768 external calls, leaving four. Its longest stack path is 403,904 bytes plus the original 4,096-byte reserve.

The static source application reconstructs and reverses all 46 source/tool files. The frontend application reconstructs and reverses all 13 modules. Only the original two-line complex-literal guard changes in `_rankn.py`; the entire F64 `_tensor.py`, including self-multiply handling, remains unchanged. [Source roundtrip](evidence/source-roundtrip-recovery-r2.json) and [frontend roundtrip](frontend-roundtrip.json) retain the full comparisons.

`compose.py`, `freeze.py`, the six before/after HIA bodies and original upstream layout retain the generation inputs. Ordinary builds use the frozen `apply.py` and `frontend_apply.py` packages and their exact input indexes.

## Launcher correction and retained execution history

The first complete run passed its first 20 phases, then failed the launcher controls. The old controller constructed the earlier F64-only entry and selected the preceding client identity. The corrected controller binds the cumulative entry and its thirteen-module client.

[LAUNCHER_BINDING.json](LAUNCHER_BINDING.json) records the two exact binding replacements and reconstructs the complete original controller. All eight support/control functions, six case bodies and acceptance assertions remain byte-identical. The corrected [standalone six-control run](evidence/launcher-six-recovery-r2.json) passes, and a second fresh complete Make run passes all 21 phases. Four ordinary launcher sessions start the real native image; two single-byte changes are rejected before user code and native startup.

The original failed output, executed-code snapshot and successful output remain on the execution host. Their complete-directory archives are being published separately. This commit includes the full successful entry report and the independently rerun cold/legacy [raw archive](evidence/legacy2130-v19-complex-evidence.tar.xz), its [archive receipt](evidence/legacy2130-v19-complex-evidence-receipt.json) and its [independent postcheck](evidence/legacy-recovery-r2-postcheck.json). That archive preserves 13,129 original files; its receipt explicitly lists 89 excluded, rebuildable products.

## Recovery and scope

[RECOVERY.json](RECOVERY.json) records the loss of the earlier unpublished v19 execution volume. This `recovery-r2` source recovers the exact aggregate runtime, uses an explicit new unit layout, and has its own freshly compiled image and complete qualification. The lost layout, lost native image and unavailable raw records are not counted as results for this candidate.

The [CI workflow](../../../.github/workflows/hia-rankn-f64-complex-r41.yml) tracks the complete 466-file recorded repository dependency closure, runs the same Make target and archives outputs while preserving executable modes. The predecessor F64 workflow [passed remotely](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51231784040); the new workflow's remote result is reported separately after it runs.

This qualification covers the listed CPU image and finite populations. The existing F64 source and graph domains remain in the [F64 scope](../rankn_f64_tracked_r41_v1/README.md). Default runtime promotion and full PyTorch acceptance remain separate: the original [seventeen subsystem gates](../../../compatibility/full-acceptance.json) retain all requirements and status HOLD.
