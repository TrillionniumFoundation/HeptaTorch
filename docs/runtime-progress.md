# Current HIA implementation and remaining contracts

## Active runtime identities

| Candidate | HIA source | Native image | Current role |
| --- | --- | --- | --- |
| 3811 | 12,464,498 bytes; `73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859` | 13,209,600 bytes; `8b007c312300b34c4f3411b378c38bd66db1ee064969806761d3f36bac84aef3` | Independently reproducible scalar65/66 optimizer runtime with platform-compatible power |
| 3815 | 12,485,885 bytes; `0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1` | 13,225,984 bytes; `837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f` | 3811 plus the qualified F64 leaf-view metadata/lifetime delta |

Both sources build through 31 units with 66 products per independent build. The native image budget remains 16 MiB. The 3815 source changes three existing function bodies and adds four functions; the other 3,808 parent bodies remain byte-identical. Its projection and partition preserve all complete reachable function bodies and the original unit limits.

The [3811 portable entry](../tools/current_runtime/optimizer_scalar66_powcompat3811_v1/README.md) restores its source and original toolchain from committed inputs. Its default all-matrix reproduction with beta27 has completed all 11 phases, reproducing every frozen product byte and mode. The root Makefile exposes this entry as `native3811-reproduce`; the canonical800 default target remains separately bound to its historical full-gate source.

## Closed scoped blockers

### Full binary64 optimizer options and mixed parameters

The [3811 complete original regression archive](../tests/adam_scalar66_powcompat3811_v1/actual-v1/) contains native execution and pure replay of the frozen matrices:

| Matrix | Cases | Cycles | Snapshots | Compared fields | Native frames |
| --- | ---: | ---: | ---: | ---: | ---: |
| F32/mixed public48 | 48 | 384 | 9,312 | 111,744 | 37,536 |
| Binary64-option F64 wide8 | 8 | 64 | 1,552 | 18,624 | 6,252 |
| Boundary88 | 88 | — | 3,064 | Transaction assertions | 8,976 |

The numerical matrices have zero differences against their unchanged fixed references. Boundary88 checks the declared transaction and refusal contracts; its extreme-counter refusals do not establish equivalence to unrestricted PyTorch step states.

### Platform power and cancellation near beta = 1

The prior correctly rounded power path and the fixed PyTorch platform power can differ by one binary64 word. Bias correction subtracts that power from one, making the difference observable in optimizer updates. The HIA platform-compatible log/exp/power path follows the required operation order and keeps the earlier correctly rounded implementation available in its original scope.

The [standalone implementation and evidence](../tools/current_runtime/optimizer_platform_power_v1/) retain the upstream MIT-licensed Arm optimized-routines attribution, complete HIA source, paired build and all 5,713 qualification inputs. Of those, 5,663 valid inputs match the frozen platform words; 50 invalid inputs are rejected. Independent malformed-input controls and a fresh portable reconstruction are recorded separately in that package.

Two full optimizer experiments demonstrate the correction:

| Fixed experiment | Old3802 field differences | New3811 field differences | Scope per image |
| --- | ---: | ---: | --- |
| Beta27, `beta = 1 - 2^-27` | 224 | 0 | 16 cases; 3,104 snapshots; 37,248 fields; 12,504 frames |
| Large F64 step, `beta = 0.9999999999362398` | 187 | 0 | 16 cases; 3,136 snapshots; 37,632 fields; 12,632 frames |

The [beta27 archive](../tests/adam_beta27_power_f64_public16_v1/evidence/complete-before-after-v1/) preserves all 562 originals and all bound inputs. The [large-step archive](../tests/adam_large_step_f64_public16_v1/evidence/complete-before-after-v1/) preserves all 597 originals and all bound inputs, including both full sources, paired products, fixed reference, complete public traffic and the original numerical failures. Its separate restorer actually reconstructed every byte and mode.

The large-step test initializes optimizer state through a real update, obtains the existing scalar `step` through the public accessor, fills it to 3,845,639,950 and executes a real update at 3,845,639,951. The observer and pure reader check held Tensor identity, the fill's single Version increment, all snapshot fields and every saved command. The source was frozen before native execution. Five negative controls reject altered packet, ledger, tensor and fill observations. The numerical comparator executes neither native code nor Torch.

The unchanged large-step plan, reference, observer body, wire reader and comparator also pass on [joint3815](../tests/adam_large_step_f64_public16_v1/joint3815-v1/). Its admission reconstructs the whole source delta, verifies both complete builds and checks all 66 product modes on both sides.

### Genuine F64 leaf views and held-state lifetime

The earlier full14 matrix failed while setting `requires_grad` on a genuine F64 view of an untracked plain base. The repaired runtime validates the live base, generation, Storage and Version relationships and the precise leaf-view state before accepting that public transition. The global derivative contract remains independently tracked.

The [fresh3815 public evidence](../tools/current_runtime/f64_leaf_view_joint3815_v2/evidence/complete-public-raw-v1/) preserves 1,378 original observation records and its actual independent restoration/replay. The same integrated native image passed:

| Matrix | Result |
| --- | --- |
| F64 genuine leaf-view wide8 | 8 cases, 64 cycles, 1,552 snapshots, all 21,728 original14 fields, 9,756 frames, zero differences |
| Storage164 | 164 cases, 9,094 frames, 25,164 checks, native and pure replay pass |

The raw public evidence archive explicitly identifies its included receipts. Full ELF/object preservation belongs to the corresponding separate cold-build archive. The earlier reset-lost 3815 raw output was not used as recovered evidence: the source, dual build and original tests were actually run again.

## Remaining implementation work near the active candidate

1. **F64 step beyond the u32 exponent domain.** The 065/066 step helper rejects a post-update IEEE exponent above 1054, and its power helper separately rejects integer exponents above 4,294,967,295. The next explicit protocol version must use the actual updated F64 step word while preserving the older versions' contracts. Public state fills around 2^32 and the representable-step behavior around 2^53 need their own fixed-reference execution.
2. **Wider genuine-view training.** The eight-case full14 matrix establishes its specific metadata and optimizer behavior. Mixed48 genuine-view coverage and actual differentiation through F64 leaf views require their own native requests, fixed references and full replay.
3. **Storage tail semantics.** The preserved strict Storage8 result is six passing and two failing cases. The two length-nine MSE cases differ in bytes outside the logical tensor extent. Their original full-storage expectations remain unchanged. Any deterministic allocation/fill contract needs explicit reference observations and an implementation with its own scope.
4. **Whole-runtime successor qualification.** The canonical800 35-group and F64-view results belong to their recorded source and image. Successor owner tables, source admission, numerical contracts and original refusal/success mappings need complete same-image qualification before those gates can be promoted.

## Full-contract blockers

The authoritative [full acceptance ledger](../compatibility/full-acceptance.json) freezes 2,590 native declarations, 688 derivative declarations and all 17 subsystem gates. None of the complete subsystem gates is closed. The following requirements remain broader than the scoped CPU work above.

| Gate | Remaining complete contract |
| --- | --- |
| `module-abi` | Complete public Tensor ABI, signatures/effects, foreign resources and module/resource graphs |
| `storage-lifetime` | External/device allocation, concurrent strong/weak ownership, custom deleters, arbitrary alias paths and durable restore |
| `dtype-layout` | All dtype promotion/conversion modes, ranks, dense/sparse/compressed/nested/quantized/complex layouts and devices |
| `native-schemas` | Every complete frozen declaration, generated overload and required backend/dtype/layout variant |
| `views-mutation` | General strides, offsets, overlap, alias history, out/inplace variants and all mutation/error semantics |
| `autodiff-transforms` | Complete reverse/forward/higher-order differentiation, hooks, custom functions, checkpointing, batching and functional transforms |
| `frontend-dispatch` | Python/C++ objects and exceptions, schema dispatch/meta execution, overrides, contexts and extension registration |
| `neural-networks` | Module/parameter/buffer trees, train/eval state and all functional, attention, recurrent, convolution, pooling and normalization modes |
| `optimizers` | All optimizers/schedulers, state dictionaries, serialization, groups and capturable/differentiable/backend modes |
| `rng-determinism` | Complete generator algorithms/state, distributions, device streams, determinism and reproducibility contracts |
| `serialization` | Save/load and state dictionaries, tensor/storage alias restoration, formats and compatibility |
| `accelerators` | CUDA/ROCm/MPS/XPU execution, allocation, kernels, streams, events and numerical/error behavior |
| `distributed` | Collectives, distributed autograd, DDP/FSDP/DTensor and process/failure semantics |
| `compiler-export` | Graph capture, export, decomposition, symbolic shapes and compiler execution contracts |
| `data-pipelines` | Dataset/DataLoader/sampler, workers, shared/pinned memory, collation and lifecycle behavior |
| `platform-packaging` | Supported operating systems/architectures, installation, extension ABI and release packaging |
| `final-integration` | Complete source-bound end-to-end qualification of all declarations, derivatives and subsystem contracts |

These are implementation and qualification requirements. A larger function count or a passing finite suite cannot change their status by itself. The [canonical800 procedure](current-runtime.md) and [historical complete run](../validation/current-runtime800/native-execution-20261208/README.md) retain the 35 groups / 16,365 cases and separate 1,124-case / 1,175-session F64-view gate as the established full-matrix baseline.
