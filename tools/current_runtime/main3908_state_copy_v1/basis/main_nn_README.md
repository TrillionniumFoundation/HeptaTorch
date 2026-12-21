# Native Module and Parameter objects

`bindings/python/heptatorch/nn.py` adds model registration around the HIA Tensor
runtime. `Parameter(data)` creates a distinct native leaf sharing Storage and
Version with its input. Detaching and enabling gradients form one atomic native
request, so a refused transition cannot leave an orphaned detached allocation.
The input's derivative graph remains independent.

`Module` provides automatic parameter and child registration, explicit buffer
registration, persistent and nonpersistent buffers, registered `None` values,
hierarchical lookup, duplicate-aware traversal, train/eval state, gradient
flags and gradient clearing. Shared children and tied parameters retain their
identities. Child cycles are rejected.

`state_dict()` returns ordered detached native aliases. Every value retains
actual Storage independently of the source public handle and observes later
source mutation. Nonpersistent buffers and `None` entries are omitted.
`keep_vars=True` returns the registered objects. The dictionary remains bounded
by its native sessions; it is not a serialized checkpoint. Detached aliases
have explicit `release()` lifetimes, like other native Tensor objects.

`Sequential`, `Identity`, `ReLU`, `Sigmoid`, `Tanh` and mean `MSELoss` compose
native operations. A custom Module can use `session.linear` with registered
weight and bias Parameters. Python supplies no tensor arithmetic or derivative
fallback.

## Validation

The sixteen-case runner checks actual values, gradients, alias metadata and
lifetimes: independent F32/F64 leaves, a rank-5 scan derivative, shared trees,
registration refusals, recursive train/eval, shallow state, gradient clearing,
affine/MSE derivatives and sequential execution. Each case uses its own HIA
process. The runner retains every request and response; an independent byte
reader checks all trace hashes, envelopes, command/result pairs, unchanged
executable identity and clean process exit.

```sh
python3 -I -S -B tests/native_python_nn_v1/run.py \
  --binary /absolute/path/to/heptatorch \
  --sha256 FULL_EXECUTABLE_SHA256 \
  --output /absolute/new/module-results
```

The final 31-unit cold-built image
`ef66e5238e1b01cc602a695346106884627b1692bbc22481b1843a0b14b45b89`
passes all sixteen original cases with 291 complete frame pairs. The final
source snapshots include the official `nn` export, `optim.py`, `nn.py`, the
transport, the Tensor/rank-N bindings and the runner. All sixteen case bodies
and assertions match the original failing-run fixture at the Python AST level.

The complete evidence archive preserves the progression without changing the
old results:

| Archived group | Native image prefix | Module result | Remaining observed failure |
| --- | --- | --- | --- |
| `nn-initial3924` | `c0d3543464a91c78` | 14/16 | F64 detached leaf enable and rank-5 command-reference response. |
| `nn-f64-owner-only` | `428b2f5bc1ce0ecd` | 14/16 | Native response returns an unresolved in-frame reference for F64/rank-N. |
| `nn-canonical-ref-fix` | `e713f2d794556e5c` | 15/16 | Tracked F64 all-element sum is refused by the native runtime. |
| `nn-cold-final` | `ef66e5238e1b01cc` | 16/16 | All original cases pass within the stated scope. |

The client keeps its complete canonical-handle check. The F64 case still
executes `(parameter * parameter).sum().backward()` and checks independent
Parameter gradients. The final result depends on the native F64 sum change in
`tools/current_runtime/f64_sum_ad_v1/`; an explicit-seed workaround does not
replace that assertion.

`probe_parameter_leaf.py` records twelve detach/gradient transitions without
assigning a qualification verdict. The `parameter-leaf-before` archive group retains
the two low-rank F64 gradient-enable refusals and two rank-5 integral/bool
detach refusals alongside the eight successful cases and complete traffic.

The example combines Module state and `optim.SGD` for five native training
steps. Actual losses are `13`, `7.3125`, `4.11328125`, `2.313720703125` and
`1.3014678955078125`; final weights are `[0.474609375, 0.7119140625]`.
`module-example-before` retains all 114 original frame pairs and a clean native
exit. `module-example-cold-final` records the same verified five-step behavior
on the final cold-built image, again with all 114 frame pairs.

```sh
python3 -I -S -B examples/native_module.py \
  --binary /absolute/path/to/heptatorch \
  --sha256 FULL_EXECUTABLE_SHA256 \
  --trace /absolute/new/module-training
```

## Complete observation archive

`evidence/completed-f64-sum-v1/index.json` and
`evidence/completed-f64-sum-v1/observations.tar.xz.b64` contain the complete raw
traffic, reports and available original source fixtures for the named runs.
The archive also includes the independent native sum matrix: 4/30 on its
preceding image and 30/30, 591 frame pairs on the final cold-built image.
No failed case or original request/response stream is omitted from an archived
observation directory. XZ compression reduces repeated bytes.

The cold-build metadata group contains the complete build report, all original
limit measurements, the exact source change and fixed parser/stack-inspector
sources. It identifies the native image and object bytes by hash; executable
and object files are reproduced by the delivered native builder rather than
embedded in this observation archive.

```sh
python3 -I -S -B tests/native_python_nn_v1/restore.py \
  --bundle tests/native_python_nn_v1/evidence/completed-f64-sum-v1 \
  --index-sha256 37d40e1203364fc3de62764a65b1e4e98b0fd91c573ffb4fe39d43911e5270e5 \
  --output /absolute/new/restored-module-observations
```

Restoration checks the entire expected index, encoded stream, XZ stream,
decompressed tar, every member's bytes and mode, safe paths and complete member
population. It creates new physical files and executes neither archived code
nor native images.

## Scope

Registration and shallow-state behavior were checked against frozen PyTorch
commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`:
`torch/nn/parameter.py` (Git blob `052f16b5c410df773b23c2ca45df611f34daf423`) and
`torch/nn/modules/module.py` (Git blob `5e655d116e2472b7520cab9302e9503a53d3d512`).
Numerical verification uses explicit analytic results and real HIA execution,
not an independently executed Torch oracle.

Parameter construction requires a live input Tensor. Checkpoint loading, hooks,
device conversion, random module initialization and the complete neural-network
API remain unimplemented here. Native dtype, shape, derivative and resource
boundaries still apply. Full frontend, neural-network, serialization and
whole-PyTorch acceptance remain open in `compatibility/full-acceptance.json`.
