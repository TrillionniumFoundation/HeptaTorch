# Native HIA rank-N I64 arithmetic with default TensorIterator layout

Opcode 150 adds CPU I64 `add`, `sub` and `mul` with the fixed PyTorch default
output-layout rules for rank 0–64 operands. It preserves the original operand
layouts, creates a fresh result, and writes each logical result through the
result's actual checked strides. Opcode 149 continues to provide its original
explicit C-contiguous interface. The exact wire and geometry contract is in
[PROTOCOL.md](PROTOCOL.md).

The complete **1,383-function** source has passed its first cold native build:
**27 freshly compiled objects**, a **5,898,240-byte Linux x86-64 executable** and
the unchanged compiler, linker and resource checks. Independent native
qualification now passes all 2,559 fixed-Torch input pairs and 7,677 requested
operations, including exact default strides and physical bytes for all 7,485
successful outputs. Complete raw records, independent replay and a fresh archive
restore/replay are in [the test package](../../../tests/rankn_i64_default_binary/README.md).

## What changed

The parent is the exact 1,365-function source
`2240e7d0100a660013a7783aacdfd9800e24a79992357b0b7777e2d486b4e4b4`.
Only its outer `command` body is replaced. All **1,364 other parent bodies are
byte-identical**, including the complete 147, 148 and 149 implementations.
An exact renamed copy preserves the previous dispatcher. Eighteen functions
are added; deleting those additions and restoring the prior dispatcher
reconstructs the entire parent exactly.

The [portable composer](compose.py) checks more than function population. It
verifies that the new command's validation and error precedence are exact
copies of opcode 149, that allocation and admission differ only at the layout
and fill calls, and that both input read paths and arithmetic are copied
unchanged. The only difference in the copied fill loop is its output store.
That store resolves the result's real strides with `rankn_checked_linear_offset`
and the actual live Storage capacity before writing a value.

The complete [source-admission receipt](evidence/source-admission.json) records
the parent composer, all input hashes, the declared changes and the whole-source
inverse. It also carries the parent's earlier 1365→1353→1347 composition proof.
No previous package is edited to add opcode 150.

## Default layout planning

The layout rules follow the fixed
[`TensorIterator.cpp`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp)
source, Git blob `427a732b852ce00864bbfbf3bc5e3ac2233555fd`.
The independent [authoring model snapshot](evidence/layout-authoring-model.py)
and [model-origin receipt](evidence/layout-model-origin.json) retain the exact
model used to design these HIA bodies. Its 7,011 successful default-stride
comparisons and 192 broadcast refusals are model evidence, not native runtime
qualification.

Equal input shapes try C-contiguous, channels-last and equal-stride dense
fast paths in that order. The dense predicate follows a complete stride chain
over dimensions larger than one: the next required stride starts at one and
multiplies by the corresponding extent until it reaches the validated element
count. This supports rank 64 without packing axis indices into one machine word.
Singleton strides are preserved when the dense fast path applies.

The fallback uses a separately allocated u64 permutation array, initially
reversed. Its insertion sort preserves the upstream ambiguous-comparison
behavior. Operand byte strides are formed modulo 2^64 and compared as signed
words; missing or expanded singleton axes have stride zero. This handles
large singleton strides without substituting unsigned element-stride order.

A fully reversed final permutation receives ordinary C strides. Other
permutations receive dense strides in their selected physical order. On empty
shapes, multiplying by an actual zero extent produces subsequent zero strides,
which can differ from C layout. The code does not replace that result with C
strides. Every nonempty result write uses the chosen real geometry.

The fallback permutation's private hold is captured immediately and released
before constructing the result. The existing Tensor constructor then gives
the output independent geometry, data Storage and Version. Inputs acquire no
new reference or history edge.

## Checked finite domain

The operation keeps opcode 147's rank, dtype, nonnegative input stride, size,
element-count and owner limits. Arithmetic wraps modulo 2^64. A new result is
allocated even when empty, and empty results skip all operand element reads.

The output stride domain is explicit. C strides must fit signed-64 element
metadata. The dense fast path preserves already admitted input strides. For
generic reordered allocation, every byte stride assigned to an axis must fit
nonnegative signed 64-bit. A division check rejects a required overflowing
product with status 2. Zero from an actual zero extent is retained; overflow
is never clamped, wrapped or converted to C layout. The unused product after
the last assigned stride is not required.

Actual Torch outcomes outside this checked domain must be recorded separately.
The implementation does not treat potentially overflowing upstream signed
expressions as unlimited integers. Mixed dtype, scalar promotion, alpha,
division, in-place or out variants, autograd and GPUs remain outside this
opcode's finite contract.

## Reproduce the complete cold build

Use CPython 3.12 with assertions enabled and these fixed native tools:

| Tool | SHA-256 |
| --- | --- |
| `stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| `stack-linker-session` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

Run from the repository root with fresh output directories:

```sh
default_binary_output=/absolute/path/to/new-default-binary-build
default_binary_compiler=/absolute/path/to/stack-module-compiler
default_binary_linker=/absolute/path/to/stack-linker-session
default_binary_builder=tools/current_runtime/integrated_is_set_to1317_v1

python3.12 -I -S -B tools/current_runtime/rankn_i64_default_binary_v1/compose.py \
  --output "$default_binary_output/composed"

python3.12 -I -S -B "$default_binary_builder/partition_portable.py" \
  --runtime "$default_binary_output/composed/aggregate.hepta" \
  --rng "$default_binary_builder/rng03.hepta" \
  --owners "$default_binary_builder/owners.hepta" \
  --name rankn-i64-default1383-v1 --prefix rankn_i64_default1383 \
  --output "$default_binary_output/source"

python3.12 -I -S -B "$default_binary_builder/build_portable.py" \
  --manifest "$default_binary_output/source/manifest.json" \
  --source-root "$default_binary_output/source" \
  --compiler "$default_binary_compiler" --linker "$default_binary_linker" \
  --output "$default_binary_output/native"
```

The additional bodies cross a normal partition boundary, so this candidate has
27 objects. No tool limit was raised. The builder retains every actual source,
object, process output and link transaction. The package reconstructs the
aggregate from complete replacement/addition bodies rather than checking in
another large aggregate file.

## Actual evidence

| Check | Observed result |
| --- | --- |
| Complete 1383→1365 inverse and 1,364 unchanged parent bodies | PASS, [source admission](evidence/source-admission.json) |
| Derived command, allocation and input-fill bodies | Exact declared transformations checked |
| Complete partition | PASS, [partition receipt](evidence/partition.json), 27 units |
| First cold compilation and link | PASS, [build receipt](evidence/cold-build.json), no reused objects |
| Required stack | 167,632 bytes including the unchanged 4,096-byte reserve |
| Original 1365 image rejects opcode 150 | PASS, all three actions return status 4 with complete rollback |
| Native count and huge-empty stride-domain controls | PASS, seven fixtures, all three actions, 104 frames |
| Independent actual-Torch numerical, layout and lifetime qualification | PASS, 2,559 pairs, 7,485 successes, 192 broadcast refusals, 8,109 frames |
| Actual alias/transaction/resource controls | PASS, 12 lifecycles, three positive local-reference chains, eight late failures, three real allocation refusals and recovery |
| Independent complete replay and fresh archive restore/replay | PASS, all 8,109 frames and 368 rollback observations |
| Re-executed inherited Tensor and legacy behavior | PASS, original 1,656 Tensor cases and 423-frame coexistence matrix on the new executable |

The [parent-control receipt](evidence/parent-control.json) binds the exact
1365 source, 26 compiled objects, pinned tools and executed image. With a valid
rank-64 I64 left operand and a scalar I64 right operand, all three 150 actions
return status 4. The control compares 2,097,072 Owner bytes on failed requests
and 1,398,048 bytes across unchanged input reads, then releases both inputs.
Its nine frames and exact executed Python inputs are retained in
[parent-control-evidence.tar.gz](evidence/parent-control-evidence.tar.gz) with a
[member index](evidence/parent-control-archive.json). Reproduce with
`parent_control.py --binary PARENT --build-report PARENT_BUILD --output NEW_DIR`.

The separate [geometry-control receipt](evidence/geometry-control.json) checks
the broadcast-count limit, overflowing C strides, and generic allocation whose
next required byte stride would be 2^63 or 2^64. All twelve refusals preserve the
whole Owner, with 8,388,288 bytes compared. Successful controls include a generic
empty result whose largest byte stride is 2^62, a permutation in which an actual
zero extent produces subsequent zero strides, and a large empty C result.

All nine successful empty outputs have independent, subsequently reclaimed
Tensor/data-Storage/Version/geometry ownership. Both input ownership regions
remain byte-identical. The complete live-hold sets also prove that the temporary
permutation hold is released before publication and does not survive result
release. Read-only frames compare 32,155,104 Owner bytes. These are protocol
domain controls; their native results are distinct from the actual-Torch
reference qualification.

The complete observations, 104 native frames and exact seven executed Python
files are retained in
[geometry-control-evidence.tar.gz](evidence/geometry-control-evidence.tar.gz),
with a [member index](evidence/geometry-control-archive.json). This control uses
its own fixed 1,383-function / 27-object build validator; older build gates are
unchanged. Reproduce with
`geometry_control.py --binary CANDIDATE --build-report BUILD --output NEW_DIR`.

Source SHA-256:
`d1ed82a31f372755f1fbf29ef7418f12670140d8e5dbd917cdcbd32b6d577edf`.
ELF SHA-256:
`1b6bc205e0db9a4c8c596d58c699c0b533d96856b3ed1f77d1104f0c0ade1ef3`.

## Observed huge-empty compatibility differences

The independent original-Torch capture preserves six extreme empty geometries
without cloning or changing their layouts. For two geometries requiring a
generic byte stride of 2^63 or 2^64, Torch returns successful outputs while this
interface refuses the checked stride domain. All six resulting operation
differences remain open. Another geometry is rejected while constructing the
Torch input although opcode 147 admits it; its three native operations count
only as protocol-domain controls. Two geometries match all six successful
Torch operation results, and one geometry produces three paired rejections.

The exact [comparison and original records](../../../tests/rankn_i64_default_binary/README.md)
are included with the complete primary archive. They prevent a universal
default-layout equivalence claim. The [new-image inherited regression receipts](../../../evidence/rankn-i64-default-native-20261212/README.md)
are recorded separately from these finite native and protocol-domain results.

Whole-PyTorch rewrite completion and complete upstream operator qualification
remain false. Native closure is reported only for the finite interface and
the actual executed reference cases.
