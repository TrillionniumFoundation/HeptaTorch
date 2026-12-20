# Numerical and API compatibility review

Reviewed main **9a76374efd0eca348911cbd32d514ec3c005a928**, targeting PyTorch2.15.0 commit **31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457**. No acceptance flag or shared source was changed by this review.

## Contract facts

[The full ledger](../../../compatibility/full-acceptance.json) remains **HOLD**, `whole_pytorch_rewrite_complete=false`, with targets **2,590 native declarations /688 derivative declarations /17 subsystem contracts**. [The production verifier registry](../../../tools/acceptance_contracts.py) is empty; complete-contract closure remains **0/0/0**. Finite tests and internal HIA function counts are not declaration-completion counts.

The public default remains **3844/HTOPT067**. The3951 candidate has its own535-case public execution but still requires all33 source admissions, the **1,124-case/1,175-session F64-view gate**, and **35 groups/16,365 cases** on one admitted image. Source checks add no numerical cases. The ledger's admitted complete35 result remains canonical800 and `qualified_successor_images=[]`. The separate historical1009 F64-view result does not qualify3951.

The3951 projected-source digest `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3` is not an executable digest. Its recorded ELF digest is `866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac`.

## Missing implementation

[The current blocker map](../../../docs/runtime-progress.md#full-contract-blockers) and ledger still require:

| Area | Concrete remaining work |
| --- | --- |
| ABI/storage |Complete signatures/effects and foreign resources; external/device allocation; custom deleters; concurrent strong/weak lifetime; arbitrary aliases and durable restore |
| Dtypes/layouts/operators |All promotion/conversion/rounding modes, ranks, complex/quantized/sparse/compressed/nested layouts; all frozen declarations/overloads/generated/backend/dtype/device variants |
| Views/mutation |Unmutated late activation, general nonleaf parents, arbitrary view/reshape histories, larger ranks/sizes, all stride/offset/overlap/out/in-place/Version/history/error behavior |
| Autodiff |Complete applicable reverse coverage, forward/higher-order AD, create_graph, hooks, custom functions, checkpointing, batching and transforms |
| Frontend/dispatch |Full Python/C++ objects/exceptions, schemas/meta/dispatch, overrides, contexts, extension registration and public API methods |
| Networks/optimizers/RNG |Complete module/mode and functional families; all optimizers/schedulers/state/groups/backend modes; distributions/device Generators/concurrency/determinism |
| Serialization |Checkpoint/state formats, storage alias restoration, map_location, cross-version/interrupted/distributed restore |
| Accelerators/distributed |CUDA/ROCm/MPS/XPU allocation/transfers/kernels/streams/events; rendezvous/collectives/async/failures/DDP/FSDP/DTensor/state |
| Compiler/data/platform |Capture/symbolic shapes/decomposition/compile/export; Dataset/DataLoader/workers/sampling/pinning/lifecycle; supported OS/architecture packaging/extensions/profiling |
| Final integration |Complete upstream/application/performance/resource/error acceptance; retirement of active replaced consumers |

These rows group all17 obligations without changing accounting. The current Module frontend explicitly lacks checkpoint loading, hooks, device conversion and random initialization. Its shallow state_dict is not serialized checkpoint support. Python SGD remains a bounded F32 plain-SGD route: momentum, dampening, weight decay, Nesterov, maximize, foreach and fused options are explicitly unsupported even though separate low-level optimizer profiles exist.

## Missing numerical interoperability evidence

Existing3924/3940 scan480/25 results and strided3949 AD84/reshape36 results are bound to different images. They must not be summed into global coverage or transferred to3951. The older b689 original35 attempt executed13,798/16,365 cases,19 PASS/16 FAIL groups, with `all_suites_executed=false`; several failures preceded native execution, so they are not automatically arithmetic defects.

[Module16](../../../tests/native_python_nn_v1/README.md) reports16/16 native results on `ef66e523...` but explicitly uses analytic expectations, not an independently executed Torch oracle. [Shape68](../../../tests/python_shape_views_v1/run_native.py) also uses independent coordinate/value expectations and imports no Torch. These are functional native tests, not strict Torch comparisons. Tensor21, rank-N26+21 and SGD25 results likewise remain tied to their recorded images and finite scopes.

## Platform and execution constraints

Current toolchain/native scope is Linux x86-64 CPU. The3951 record retains31 units, all14 limits,32,382/32,768 external calls,359,344 bytes maximum stack path plus4,096 reserve, and a16MiB image budget. Recent differentiated F64 views retain their specified parent restrictions, rank<=4 and<=256 elements. Python literals have rank0..64, one-MiB frames,262,144 per dimension and16,777,216 elements; existing reshape output validation remains rank<=4. These are finite resource domains, not general PyTorch capacity.

Original35 preparation requires CPython3.12 and the exact fixed Torch custody. During this review, the compatibility agent observed both former3951 native image paths absent on H. A surviving build-only receipt does not provide a callable image. The exact observed oracle interpreter exists, but this increment has not imported or qualified it. Root subsequently recovered the exact866b executable from the completed Primary archive. A new independent copy binds its full receipt and all37 source/tool inputs. Fresh finite HIA tests now ran; Torch comparison remains pending.

## Independent API increment

[Tensor.flatten](../../../tests/python_flatten_v1/README.md) was absent from the checked binding. The isolated20-line addition follows pinned upstream scalar, negative-dimension, identity and explicit empty-size product rules while delegating to native reshape. **25/25 pure API fixtures and the unchanged transport regression pass.** Fresh866b execution gives **45 PASS/1 FAIL of46 flatten cases**, plus **68/68 unchanged shape/view cases**. The concrete remaining numerical/API gap is tracked-F64 reshape: flatten, direct new reshape and direct original-binding reshape all return native status7 for the same six-element tracked leaf. The failure remains preserved; no source or expected case was changed. The direct-route observations pass audits after caught refusals and confirm the old backend limitation. No Torch, source33, original35 or complete-contract qualification was added.

## Exact snapshot blobs

| File | Git blob at reviewed commit |
| --- | --- |
| Full acceptance ledger |`155985affed67989754433a69c7c62c9378ba62f` |
| Capabilities |`0aa4bead453ccf1fe0b41c2d193ca064798a3431` |
| Current runtime progress |`ef46f078df08564eb30546d19c036fba4aa5af12` |
| Continuation plan |`754fd9ec4b467109e61c98ee0dfd21f75ce42f62` |
| Production verifier registry |`0a07ad90b724ab26f30c3b0ccbd7b1398e999b39` |
| Original Tensor binding |`48f345818a516485a79df25e01987592a4c4d38d` |
| Shape68 runner |`89b78148c611cb445f123edc178d64322a4a4c63` |
| Module scope README |`ae8b012cafc48b9b794dc855f50b4d16a792cd8b` |
| SGD scope README |`a51bc8f6cbf5a578ec25c6494c4cfb3ff8b0c26a` |
