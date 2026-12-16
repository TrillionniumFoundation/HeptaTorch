# Explicit F32 backward factory modes

This source constructor derives an ordinary argument-based candidate from the exact original 2,440-function HIA source. It addresses the extra deterministic-initialization Version bump found in the empty F32 view-gradient path. The result is source-only and unqualified. The original 720-case native failure remains a failure; public qualification remains **HOLD**.

## Exact inputs and output

The parent is the complete original aggregate, Git blob `e532f842074ff33e52c9ea3c203219dcce3792d7`, 7,567,571 bytes, SHA-256 `c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e`. It is the exact source independently recorded by the successful saved-failure diagnostic at [run 49790348781](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49790348781), whose complete records are published under `reports/f32_empty_current_source49790348781/`.

The complete candidate has 2,452 functions and 7,653,654 bytes, SHA-256 `8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd`. The constructor reads and hashes the entire parent and both unchanged support units before deriving it.

| Support input | Bytes | SHA-256 |
|---|---:|---|
| `integrated_is_set_to1317_v1/rng03.hepta` | 23,515 | `7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865` |
| `integrated_is_set_to1317_v1/owners.hepta` | 19,708 | `eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e` |

The support units retain their named-export rules. Their private helpers remain local to each unit. All nineteen owner-unit imports retain their complete parameter, result, and effect signatures.

## Construction

Run from the repository root with a fresh output directory:

```sh
python3.12 -I -S -B tools/current_runtime/f32_factory_explicit_modes_v1/compose.py \
  --parent /absolute/path/to/original2440.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --output /absolute/path/to/fresh-output
```

The outputs are `aggregate.hepta` and `source-admission.json`. The admission report contains every complete original function identity, the entire original and current linked call graphs, the complete affected function edits and inverses, complete direct and transitive dependency identities, and source SSA checks. It preserves the input bytes and does not invoke a compiler, native executable, or Torch.

The existing complete cold-build route can consume the emitted aggregate with the same support files. This package does not replace its compiler, linker, partitioner, process supervision, or native admission gates. Compilation and numerical execution must occur separately.

## Native interface

The old entry remains:

```text
backward_command(Owner:mutbuf, node:u64, seed:u64, retain_graph:u64) -> u64
```

Its body passes the explicit documented default pair `(false, true)` to:

```text
backward_command_factory_modes(
    Owner:mutbuf, node:u64, seed:u64, retain_graph:u64,
    deterministic_algorithms:bool, fill_uninitialized_memory:bool
) -> u64
```

Both original callers, `dtype_original_object_command` and `f32_public_ad_v2_command`, remain byte-identical. Every other original function body, including the original factory helper, also remains byte-identical: 2,439 complete unchanged original bodies.

Twelve complete derived functions carry the flags as immutable function and block arguments through the exact backward-to-factory subgraph. All sixteen call sites inside that subgraph pass the two arguments explicitly. All original arithmetic, indexing, geometry, allocation, status handling, gradient publication, and reference-count instructions are retained by the complete literal inverses.

The leaf adds one semantic branch: the conjunction of the two flags selects the original NaN-fill loop and its ordinary Version bump. The original zero-fill loop and its ordinary Version bump still follow on success. The existing guards and all failure returns remain.

| Algorithms | Fill uninitialized memory | Successful factory path in this candidate |
|---|---|---|
| false | false | Existing zero fill and one ordinary Version bump |
| false | true | Existing zero fill and one ordinary Version bump; default wrapper |
| true | false | Existing zero fill and one ordinary Version bump |
| true | true | Original NaN fill and bump, then original zero fill and bump |

This table describes the changed source path. It is not a new native execution result. The successful path assumes the existing factory guards and Version updates succeed.

No mode is stored in an Owner, tensor descriptor, global variable, or unused header field. No Version is reset, and no mode is inferred from shape or emptiness. Existing outer wire selectors are unchanged. The new explicit native entry is available to a caller that supplies both booleans; an outer per-call four-mode wire selector is not added here. Legacy entry paths that bypass `backward_command` retain their original functions and behavior.

## Why this branch is needed

PyTorch documents that deterministic filling is conditional on both deterministic algorithms and `fill_uninitialized_memory`. The fill property defaults to true. The exact observed Torch commit's `aten/src/ATen/Context.h` initializes deterministic algorithms to false and deterministic fill to true. These are separate mode values.

Primary sources:

- [PyTorch 2.15 deterministic-fill documentation](https://docs.pytorch.org/docs/2.15/deterministic.html)
- [PyTorch 2.15 torch.empty documentation](https://docs.pytorch.org/docs/2.15/generated/torch.empty.html)
- [Exact observed Torch Context.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/Context.h), Git blob `1e1c788a9573b68875d2c52752cd47bc94b0d8f3`, 27,497 bytes, SHA-256 `154f102497a49e964842312bb4cffe83e64b278af59eec799789a6ff53a1c154`.

The actual original-source diagnostic observed private gradient Version 2 and reference Version 1 for original case index 192, before gradient getter publication. It retained the original failure and did not grant numerical qualification. The getter retained the same Storage and Version identities.

The independent actual four-mode observation, [run 49774372015](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49774372015), exercised eight original graph recipes under all four pairs: 32 graphs, 192 backwards, and 576 observed phases. Its complete published report is `reports/f32_zero_factory_modes49774372015/observation.json`. Empty view and nested-view first/rebind gradients were Version 1 under 00/01/10 and Version 2 under 11. The empty shared-leaf gradient was Version 2 versus 3. All six recorded raw F32 gradient strings for each recipe agreed across modes. The nonempty recipes and empty triangle-view-triangle recipe retained their reported versions.

Those observations support the specific branch, while leaving the original 720-case run's flags unknown: that older run did not record them. They do not establish new native correctness or individual factory initial-Version values omitted from compact logs.

## Source verification and remaining work

The checked candidate includes all 268 blocks in the thirteen new or replaced functions. Static checks cover local definitions, complete call signatures, every branch/jump argument, returns, and reachability. The largest original block has 14 parameters and its derived block has 16; the maximum new function signature has 7. The existing compiler limits remain 16 parameters, 3 results, and 256 blocks per function. The maximum affected function has 67 blocks.

The source ledger records all 486 complete per-function edits and their forward, positional-inverse, and global-literal-inverse replay, plus the complete two-edit aggregate transformation and both whole-file inverses. All 51 direct boundary callees remain byte-identical. All 676 complete transitive dependencies in the affected backward closure remain available. Both complete support files are unchanged.

These checks were performed on complete source strings in JavaScript. Python execution, native compilation/linking, compiler stack/resource acceptance, the complete 720-case numerical rerun, and actual four-mode native/reference comparison remain pending. Any future qualification must retain the original full case denominators, original Owner/publication predicates, exact complete artifact custody, and declared process budgets. No ancestral PASS is transferred to this candidate.

## Two independent native builds

The additive `build.py` driver runs the complete constructor again, partitions the resulting aggregate with the unchanged 1,317-era portable partitioner, and invokes the complete image16 portable builder twice in separate fresh directories. It uses the same pinned native compiler, linker, parameter/object limits, per-tool 120-second timeout, and native stack inspector as the existing complete-runtime route.

```sh
python3.12 -I -S -B tools/current_runtime/f32_factory_explicit_modes_v1/build.py \
  --parent reports/f32_factory_explicit_modes_v1/original2440.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker-image16 \
  --output /absolute/path/to/fresh-application
```

Each build compiles all 44 objects and links its own executable. The driver compares every byte of both sets of 44 objects and both final executables, retains both complete original build reports, and rechecks all bound source/tool inputs and their saved copies. Source construction and partitioning each have a 600-second outer budget; each complete cold build has 7,200 seconds. The original native subprocess limit remains 120 seconds per invocation.

The workflow `hia-f32-factory-explicit-modes.yml` rebuilds the exact fixed toolchain, performs those two builds, and stores a complete TAR with an independently reread byte/mode/member inventory. Its source preflight checks all 15 fixed source inputs before bootstrapping. Its own construction does not execute the resulting runtime or Torch. A successful build report therefore cannot resolve the outstanding 720-case or four-mode numerical obligations.

The initial builder review identified two missing outer snapshots for the linker lock and stack inspector. The final driver includes both complete pinned files. The independent review is `reports/f32_factory_explicit_modes_v1/cold-builder-peer-review.json`.
