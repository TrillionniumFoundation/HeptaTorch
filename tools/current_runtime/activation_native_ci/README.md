# Fresh native activation execution on CI

`activation-native.yml` runs twelve mandatory, independent jobs while retaining
the existing `native-extensions.yml` 933-function workflow unchanged. Each job
starts from the checked-out commit, recovers the pinned HIA compiler/linker,
cold-builds the fixed858 preparation, regenerates the exact1020 or1027 parent, and
runs the existing successor source controls and two-cold build driver. There
is no downloaded candidate ELF or reused application object.

The jobs execute these complete existing suites, without slicing their cases:

| Job | Actual image | Required producer scope | Required independent reader |
| --- | --- | --- | --- |
| `integrated-softplus` | 1027 | 2,984 cases, 2,216 first backwards | Complete main numerical and physical replay |
| `integrated-silu` | 1027 | 820 cases, 772 first backwards | Complete main numerical and physical replay |
| `integrated-composition` | 1027 | 450 compositions, 450 first backwards | Original composition numerical and physical replay |
| `logsigmoid-main` | 1029 v4 | 2,376 cases, 1,192 first backwards, including 928 direct-leaf cases | Complete main numerical and physical replay |
| `logsigmoid-lifecycle` | 1029 v4 | 29 lifecycle/dtype cases, three additional transactional saved-free controls, three exact partial saved-free controls, and one actual forward-resource case | Saved numerical and complete resource physical replay |
| `logsigmoid-backward-resource` | 1029 v4 | Actual transactional backward OOM and recovery | Saved numerical and complete backward-resource physical replay |
| `unified-softplus` | 1036 | 2,984 cases, 2,216 first backwards | Complete main numerical and physical replay |
| `unified-silu` | 1036 | 820 cases, 772 first backwards | Complete main numerical and physical replay |
| `unified-logsigmoid` | 1036 | 2,376 cases, 1,192 first backwards, including 928 direct-leaf cases | Complete main numerical and physical replay |
| `unified-composition` | 1036 | 804 compositions; all original 450 preserved plus 354 LogSigmoid compositions | Original composition numerical and physical replay |
| `unified-lifecycle` | 1036 | 29 lifecycle/dtype cases, three transactional and three partial saved-free controls, one actual forward-resource case | Saved numerical and complete resource physical replay |
| `unified-backward-resource` | 1036 | Actual transactional backward OOM and recovery | Saved numerical and complete backward-resource physical replay |

The six `unified-*` jobs bind the same1036 source
`97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105`
and ELF `f466f87ecf57820ea63a4573bfe0eb1a97b70e69454d79cdff88ac8501cc0e56`.
Their workers are whole-file reversible derivations of the existing complete
observers. All original numerical, lifetime and resource functions are retained.

Each runner has its own pinned CPU PyTorch virtual environment, original wheel
archive and installed-member custody snapshot. The original strict worker
owns the supplied oracle lock. The unchanged `run_local.py` captures the actual
supervisor process, stdout/stderr and termination before the independent reader
accepts the final live seal, every original native frame, every Owner capture,
all saved references and the full source/evidence census. The readers execute
no native child and import no Torch. All twelve jobs must succeed; a failing job
does not cancel the others.

## Run one job locally

Prepare the fixed runtime with the existing driver, install the reference
exactly as declared in the workflow, and then run:

```sh
python3.12 -I -S -B tools/current_runtime/activation_native_ci/ci.py \
  --repository /absolute/HeptaTorch \
  --suite logsigmoid-main \
  --prepared-runtime /absolute/fresh-fixed858 \
  --oracle-python /absolute/strict-reference/bin/python \
  --oracle-lock /absolute/shared-oracle.lock \
  --output /absolute/fresh-logsigmoid-ci
```

`--output` must be fresh and outside both the checkout and the prepared runtime.
The driver preserves the oracle interpreter's venv path; it does not resolve
that symlink to the system interpreter. The preparation paths are the actual
existing outputs `candidate/aggregate.hepta`, `inputs/stack-module-compiler`
and `inputs/generator-session-linker`.

The orchestration uses whole-file pins for the existing producers, supervisor,
readers and preparation tools. A source change requires reviewing the change
and updating its pin; the original verifier predicates remain unchanged.
Process failures are retained as failures. `report.json` is written only after
the entire selected strict suite and its complete independent replay succeed.
The workflow archives evidence with `tools/archive_evidence.py` to preserve
original POSIX names and modes, uploads failures as well as successful runs,
and requires a finalized artifact ID and digest.

These are bounded successor-image activation gates. Their successful execution
does not qualify every original canonical-runtime suite, transfer a pass to
another image or establish full PyTorch replacement. All three image identities
have separate source/build/execution evidence. The1036 jobs explicitly require
fresh execution of both the component matrices and the mixed-operator graphs.
