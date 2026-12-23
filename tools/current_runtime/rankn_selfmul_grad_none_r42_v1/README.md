# Native self-multiply retained-gradient state

This increment makes `retains_grad` query the native retained-gradient binding for validated rank-5 through rank-64 F64 self-multiplication outputs. Clearing `output.grad` preserves the retention subscription, including after backward, graph release and release of the input's public handle. An externally held old gradient keeps its original Storage and Version; a later backward publishes a fresh output-gradient binding.

The source builds on cumulative V25r2. That predecessor already implements self-multiply `grad = None` and retained-gradient updates on saved-version errors. This increment changes only the complete HIA `retained_query` function, routing the existing `r41_selfmul_valid` domain to the existing native query. No tensor data, gradient state or arithmetic is implemented in Python.

## Source and native products

| Property | Value |
| --- | --- |
| Changed function / owner unit | `retained_query` / `scan3920v1_28` |
| Functions / units | 3,965 / 42 |
| Unchanged complete function bodies | 3,964 |
| Instruction change | +3 |
| External calls / original limit | 32,088 / 32,768 |
| Remaining external-call slots | 680 |
| Complete source/tool inverse | 46 files |
| Module dependency graph and compiler limits | Unchanged |
| Candidate image SHA256 | `44f85bdfef50ba0cb8015b286caeb0e7038b2c7f6c01bbae3fbc5caf3ffb2e40` |

`apply.py` requires the complete pinned V25r2 runtime, manifest, compiler driver and stack inspector. It verifies signatures, effects, function order, complete runtime and owner-unit inverses, every remaining body, all original source limits and the complete module dependency graph. `PASS_SOURCE_ONLY` describes that transformation; native qualification is recorded separately.

## Complete reproduction

Use Python 3.12 with all three isolation flags and an absent output directory whose parent exists:

```sh
mkdir -p build
python3 -I -S -B tools/current_runtime/rankn_selfmul_grad_none_r42_v1/reproduce.py \
  --repository "$PWD" \
  --output "$PWD/build/r42-selfmul-gradient-state"
```

The entry first runs the published, unchanged 36-phase V24 reproduction. Hosts without the native `/proc/self/task/<pid>/children` file can explicitly select the original supervisor adapter with `--supervisor-children proc-stat`.

An existing complete V24 reproduction can be supplied through `--baseline /absolute/v24/output`. Its complete source, image, client, original phase receipts, population lists and original native traces are validated. A partial run or a run with filtered cases cannot qualify this path. The final report distinguishes a baseline executed by this entry from a supplied baseline.

The remaining phases apply V25r2 and this delta, cold-compile both images with all 42 units and one link each, run the same sixteen gradient-state scenarios on both, execute the unchanged sixteen error cases, replay all original V24 native sessions, and execute the current public Python client tests. Reports, raw native frames and process output remain beneath the chosen output directory. Any failed phase produces `FAILURES_PRESERVED` with its exact process output.

## Regression populations

`run.py` has sixteen fixed scenarios: rank 5 and rank 64, a leaf or dense tracked-view input, and clearing before backward, after backward, after graph release or after public input release. Exact dyadic rational derivatives independently check the numerical values. Tests also check complete forward and seed preservation, idempotent clearing, retained subscription state, leaf accumulation, gradient-object replacement, independent Storage and Version, explicit handle revocation and native audits. Every session is replayed byte for byte.

The unchanged `rankn_error_grad_r41_v1/native.py` compares all sixteen saved-version/freed-graph scenarios with the frozen actual-Torch reference, including all 32 error events. The reproduction executes no new Torch process.

`replay_baseline.py` validates and replays **2,457 original native sessions in 22 populations**, containing **228,140 complete request/response frame pairs**. It excludes duplicate saved replays and restored historical evidence, and saves every actual candidate trace. Source responses and candidate responses must match completely, including error responses and metadata. Deterministic replay is a regression check, not an independent mathematical oracle. The replay controller has 39 stdlib control tests:

```sh
python3 -I -S -B tools/current_runtime/rankn_selfmul_grad_none_r42_v1/test_replay_baseline.py
```

The live client gate consists of 18 transport-validation methods, nine native gradient methods and eight native self-multiply methods. The last group covers both tested ranks and includes native saved-version failure after `no_grad` mutation. No skipped method can pass the entry.

The [qualification record](QUALIFICATION.json) records the completed entry and the separate 34-test [gradient-mode gate](../../../tests/python_grad_mode_r42_v1/README.md). Its 670-member evidence archive includes the complete new native case traces, source/build reports, phase output and the full old-wire summary. The old-wire session bodies remain in the recorded execution output and can be regenerated by the public entry.

## Full-project acceptance

The whole-project status remains `HOLD`. The frozen 2,590 native declarations, 688 derivative declarations and seventeen complete subsystem contracts still require their full qualifications. This increment closes the stated retained-gradient query boundary and retains the cumulative predecessor domain; it does not promote the default runtime.
