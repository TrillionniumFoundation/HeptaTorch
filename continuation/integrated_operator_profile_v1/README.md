# Integrated operator profile v1

This is an explicit, independently identified profile named `operator-inputs-gc-f64-leaf-heaviside-power-v1`. It combines the existing experimental GC and selected-input baseline with three complete HIA function changes: the two I64 Tensor/Tensor power functions and the F64 private leaf-buffer merge. Its complete public client exposes both I64 Tensor/Tensor `heaviside` and `pow`.

The original 775ed, F64 2c1c and power 36fe profiles remain frozen. This package changes no default build or package import and transfers no ancestor numerical qualification.

## Fixed scope

| Component | Current contract |
| --- | --- |
| Aggregate | a2bc0a6b6c001b4ec84d220f84dd51704541d3b1; 14698981 bytes; SHA-256 19e4bb07b0f2b3d487a07bc83d0e8d1b3cf53ee90063312d4b1220bd2ee4ce03 |
| HIA structure | 4,230 functions; 43,460 blocks; 199,784 assigned instructions |
| Physical build | 53 modules; 53 compiler processes and one link process per independent build |
| Results | 57 complete products per build; all products compared across two fresh builds |
| Original object identities | 44 complete original objects per build |
| External calls | 22,463 actual ELF relocations per build |
| Public client | One complete 14-module package; three files changed, eleven unchanged |
| Runtime closure | 111 complete fixed files; 46 Python files; 23144485 bytes |

The changed HIA definitions belong to distinct units: `rankn_i64_binary_combine` in unit08, `rankn_i64_default_command` in unit13, and `f64dag_leaf_buffer_v1` in unit18. Their parameter types, result types and effects remain unchanged. The frozen power delta renames its local parameters and entry block; those complete before/after headers are explicitly retained. The two HIA composition orders produce identical complete aggregate bytes. Complete inverses recover 775ed, 2c1c and 36fe.

The F64 change affects a private unpublished gradient merge. Existing public gradient accumulation and its version bump remain unchanged. The historical failing case27 did not retain its actual gradient fields; this package does not reconstruct them or claim that its cause has been experimentally confirmed.

The client applies the complete power delta and then the complete Heaviside delta. The Tensor and functional-binary files commute under these edits. The canonical `__init__.py` places the Heaviside import/export block before the pow block. Every original method, the existing eleven other modules and the canonical module/alias import contract remain intact.

## Executable SOURCE and build/read interface

The API remains:

```python
read_profile(repository, input_path, input_sha256, profile_root,
             *, profile="operator-inputs-gc-f64-leaf-heaviside-power-v1")
```

Use actual CPython 3.12 with assertions, isolated mode, no site imports and no bytecode output. The complete public SOURCE control programs require this environment. The build host is Linux x86-64 and uses only the fixed restored compiler and linker.

From the actual repository root:

```sh
python3.12 -I -S -B continuation/integrated_operator_profile_v1/build.py \
  --mode build \
  --profile operator-inputs-gc-f64-leaf-heaviside-power-v1 \
  --repository /absolute/current-checkout \
  --input /absolute/current-checkout/continuation/integrated_operator_profile_v1/input.json \
  --input-sha256 23c9d122130c6f9453c64c5c043c4963b2146b54fc13849cc7b6fc912280aca6 \
  --retained-root /absolute/fixed-retained-checkout \
  --output /absolute/fresh-integrated-profile
```

After all processes have stopped, the independent read entry is:

```sh
python3.12 -I -S -B continuation/integrated_operator_profile_v1/build.py \
  --mode read \
  --profile operator-inputs-gc-f64-leaf-heaviside-power-v1 \
  --repository /absolute/current-checkout \
  --input /absolute/current-checkout/continuation/integrated_operator_profile_v1/input.json \
  --input-sha256 23c9d122130c6f9453c64c5c043c4963b2146b54fc13849cc7b6fc912280aca6 \
  --output /absolute/fresh-integrated-profile
```

The internal `--mode source` entry accepts `--recovery-scope` for an already completed fixed recovery and a fresh `--output`. It emits all 71 source files, the separate 14-module public client and the complete SOURCE report. It is also callable by the original supervisor. It does not skip recovery or substitute a source summary for a native build.

The public reader returns the fixed profile identity, selected actual cold-a binary with its complete identity, actual client root, all fourteen complete client identities and the complete retained build report. It recomputes source derivation, original SOURCE controls, both complete stopped build groups, all products and the original custody fields. Repository, profile and retained-checkout locations must remain available and unchanged. This is not a freely movable wheel.

## Preserved controls and exact predecessor repairs

The producer calls the fixed power successor's original `bind_inputs` and `apply_power` functions using that successor's complete input. It then applies the independently fixed F64 leaf function and Heaviside client increment. Both the historical and corrected 87-file power closures remain present.

The original 05bc power producer compared three-field observed identities against a mixed source map containing sixty two-field rows and eleven three-field rows. Its generic reverse replacement also rejected the three client insertions because the inserted text contained the retained anchor. The explicit 7b54 successor preserves the complete source path set and each row's original field set; it requires the unique inserted fragment and whole-file reverse equality. The HIA replacement helper is unchanged.

The integrated SOURCE entry retains five concrete historical counterexamples: both identity-map expressions and all three client inverse rejections. It does not label the historical producer as passing.

On the actual final source and final client14 it executes the original complete power controls: 45,927 observations for actions1 through7, the original fifty recipes and183 action population, 437 power scalar observations, eight ordinary command observations, eight ordinary fill observations, and nine public routes. It also executes the original nineteen public Heaviside SOURCE controls. Those are interpreter/recorder observations, not native or Torch numerical results.

## Limits, reports and qualification

All fourteen original builder limits remain unchanged. Recovery uses its original 2,040-second parent and900-second driver limits; SOURCE retains600 seconds; each cold build retains330 seconds and each tool120 seconds. Report and physical-file bounds remain64 MiB, and the complete output-tree bound remains1 GiB. No limit is enlarged to obtain acceptance.

The original compiler/linker identity, complete stopped-process receipts and streams, 108 total tool processes, 114 product instances, all57 product comparisons and original44-object checks remain mandatory. Unit18 is the sole additional original-object exclusion because its complete source changed.

The SOURCE report retains every nested control result and all bound input/output identities. Failures retain complete error and available output-tree information. The build/read status is compile-only. The original None28/46, before2, selected-input35/48, dtype workloads, Heaviside52 and power exact-source collector are not executed by this minimal package and remain separately bounded successors. Their numerical, lifetime and Owner gates are not waived.

At sealing, hosted full-source reconstruction and interface replay have not executed CPython, the HIA compiler, a native application or Torch. The first actual build and subsequent numerical callers must establish their own results. No Actions workflow is added by this minimal package.
