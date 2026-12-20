# Native F64 scalar sum and first-order backward

This is a finite, all-element Tensor `sum()` slice for the admitted rank-0
through rank-4 F64 inputs. The reduction, gradient seed broadcasting and accumulation execute
in HIA. The Python binding sends the existing opcode 4, action 7 request.

## Recorded validation

The final native image is
`ef66e5238e1b01cc602a695346106884627b1692bbc22481b1843a0b14b45b89`
(13,664,256 bytes). All 31 units were cold compiled under the original limits.
The 27 unchanged units reproduced their complete original objects. The five
modified functions occupy four units; there is one declared import addition.

On that final physical image, with the final Python `nn` export:

| Check | Result | Complete paired frames |
| --- | --- | ---: |
| Dedicated native sum matrix | 30/30 PASS | 591 |
| Original Module and Parameter matrix | 16/16 PASS | 291 |
| Five-step Module + native SGD example | PASS | 114 |

Each matrix preserves its assertions and records complete request/response
traffic, clean native termination and unchanged executable identity. Every
original Module test body also matches the initial failing-run fixture at the
Python AST level. The final source snapshots include `nn.py`, `optim.py` and
the package initializer that imports them.

The preceding four-repair image,
`ad3685ab64cc79a48c43068bbb0ae710603e6f21e6b9f76d02c80a5a85224151`,
passes 4/30 dedicated cases. Its 26 failures are actual native status-7 F64 sum
refusals. The passing controls cover existing F32 reductions and strict
unsupported-operation and implicit-seed refusals. The complete observations,
including historical failures, are stored in the Module evidence archive
under `tests/native_python_nn_v1/evidence/completed-f64-sum-v1/`.

## Exact source and module contract

The basis is the four-repair projected runtime
`c1641640e7a4b4f842d51d8864896ecca0761a92867459bb235c5ef974019bc5`,
with 3,720 projected definitions from the 3,924-definition aggregate.
`basis.json` pins all 31 original units, their original objects, the complete
aggregate and the compiler/linker. The replacement projected-runtime hash is
`d0cb50b59fef82ed198bfd73edcf6b9100ff4ef35ae7beb80ea87f1e6c7283dd`;
the replacement complete-aggregate hash is
`df80e0475672b8af7afac8d28f965ae9085d302a81fcf64ffe2e43f488fa4546`.

| Existing function | Unit | Added responsibility |
| --- | --- | --- |
| `reduce` | `scan3920v1_19` | Allocate an owning F64 scalar, read logical elements with `tget`, accumulate with `half_addsub_f64` and record its native parent edge. |
| `f64ad_node_valid` | `scan3920v1_03` | Validate the complete scalar-sum descriptor and admitted parent chain. |
| `f64ad_backward` | `scan3920v1_18` | Validate scalar seeds, broadcast into native source-shaped storage and run the established parent backward route. |
| `typedclone2711_previous_tensor_row_release` | `scan3920v1_04` | Retain a validated sum while a later graph node still owns its parent edge. |
| `unifiedhalf2876_previous_command_argument` | `scan3920v1_19` | Admit an already-resolved F64 opcode-4 tensor argument through the complete node validator. |

There are no new function definitions, exports, operation kinds or changed
function signatures/effects. Kind 7 is the existing sum kind. The single new
import in unit 19 uses the existing provider in unit 09:

```text
fn half_addsub_f64(a:u64,b:u64,operation:u64,right_first:u64) -> (u64) effects(read,write,trap) external()
```

`build.py` compares that full import signature and its effects with the
provider. Every other import, every export, every function partition and every
unchanged function body must remain equal. The complete aggregate and the
projected runtime both have an exact source inverse to the basis. The earlier
four-repair builder remains unchanged.

The sum validator requires rank 0, one F64 element, an owning base, a gradient
flag, kind 7, one enabled parent edge, a positive earlier parent, valid
Storage/Version and gradient binding, and distinct result/parent Storage and
Version identifiers. Unused view, offset, Saved, auxiliary and second-parent
fields remain zero. Existing geometry, reference-count and binding checks are
retained.

Nested sums use local HIA block loops. Each traversal has a finite remaining
node budget and strictly decreasing parent indices. Non-sum parents use the
previous complete validator and backward implementations. The source call
graph remains acyclic and the original binary stack inspector checks it again.

## Resource limits

The build report records source bytes, total function signatures including
imports, blocks, blocks per function, instructions, function/block parameters
and results for every unit. It also records object, linker, image and stack
measurements. All fourteen original limits are checked explicitly.

| Artifact measurement | Observed | Original limit |
| --- | ---: | ---: |
| Objects | 31 | 64 |
| Largest object | 1,027,104 bytes | 1,048,576 bytes |
| Link request | 17,011,892 bytes | 33,554,432 bytes |
| Image | 13,664,256 bytes | 16,777,216 bytes |
| Maximum stack path | 354,240 bytes | 8,384,512 bytes |
| Stack plus startup reserve | 358,336 bytes | 8,388,608 bytes |

Several existing units, including unit 19 after its one new import, have 256
function signatures. Future imports in those units need an explicit partition
change; the signature limit has not been raised.

## Gradients, lifetime and refusal behavior

An implicit seed is valid because the result is a scalar. An explicit seed
must be a live F64 scalar with matching geometry; a one-element vector is
rejected. The implementation allocates native seed tensors and broadcasts with
native stores. The established command finalizer releases temporary tensors.

Sum needs source geometry rather than Saved source values. A permitted direct
leaf-value mutation therefore leaves its derivative usable. A multiplication
parent still runs its established Saved/Version checks. The tests verify
mutation status 6, freed-Saved status 5, strict seed and stale-handle errors,
and complete rollback of data, Version counters and gradient bindings when a
later command refuses an atomic frame.

The graph remains usable after all public source handles are released. Nested
sums retain released scalar parents. Repeated backward calls and explicit
seeds exercise native leaf accumulation and retained output gradients. The
noncontiguous tests use native detached leaf views; general differentiable F64
view support is a separate contract.

## Reproduction

`BASIS` is the preceding four-repair build directory containing `sources/` and
`toolchain/`. `OUTPUT` must be fresh and have room for all 31 new objects,
complete sources, link request, native image and report. Assertions must remain
enabled.

```sh
python -I -S -B tools/current_runtime/f64_sum_ad_v1/build.py \
  --basis "$BASIS" \
  --change tools/current_runtime/f64_sum_ad_v1/source \
  --output "$OUTPUT"

python -I -S -B tools/current_runtime/f64_sum_ad_v1/run.py \
  --binary "$OUTPUT/heptatorch" \
  --sha256 ef66e5238e1b01cc602a695346106884627b1692bbc22481b1843a0b14b45b89 \
  --output "$SUM_EVIDENCE"

python -I -S -B tests/native_python_nn_v1/run.py \
  --binary "$OUTPUT/heptatorch" \
  --sha256 ef66e5238e1b01cc602a695346106884627b1692bbc22481b1843a0b14b45b89 \
  --output "$MODULE_EVIDENCE"
```

`prepare.py --source "$BASIS/sources/runtime.hepta" --output "$FRESH_SOURCE"`
regenerates the exact original/replacement pairs and source-change declaration.
The published `source/` was regenerated and all eleven files matched the
executed source fixture byte-for-byte and mode-for-mode. The published
`build.py` is byte-identical to the fully executed successor builder. These
are new physical publication files; the archive records their correspondence.

## Scope still open

The matrix covers scalar through rank-4 and empty sums, ordinary and repeated
gradients, multiplication parents, shared leaves, retained gradients, released
handles, 24 nested sums, noncontiguous detached leaves, native Saved failures,
strict errors, atomic rollback, same-frame references and F32 controls. Fixed
IEEE special-value examples are included.

The reduction visits logical elements in increasing index order and adds F64
words to positive zero. Expected results are fixed analytic examples. No
upstream PyTorch build was executed, and these tests do not establish universal
bitwise equivalence with every PyTorch reduction schedule. The `dim` and
`keepdim` options, axis reductions, F64 mean, rank-5+ reductions, broader dtype
coverage, higher-order autograd, complete operation composition and complete
`nn` parity remain outside this change. The full PyTorch rewrite ledger remains
HOLD.
