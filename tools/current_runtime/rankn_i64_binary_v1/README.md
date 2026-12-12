# Native HIA rank-N I64 broadcast arithmetic

This package adds CPU I64 `add`, `sub` and `mul` for ranks 0–64. It combines the
published checked broadcast-shape and broadcast-offset HIA helpers with the
validated rank-N Tensor implementation. Each operation reads both operands,
computes modulo 2^64, and allocates a fresh C-contiguous result with independent
Storage and Version. The complete finite contract is in
[PROTOCOL.md](PROTOCOL.md).

The **1,365-function** source has passed a complete cold native build using
**26 freshly compiled objects**. The resulting Linux x86-64 executable is
**5,849,088 bytes**. The unchanged compiler, linker and stack checks remain in
force. Independent native qualification passed **2,401 paired fixtures and
7,203 arithmetic calls** against actual pinned PyTorch 2.15.0, together with
ownership, alias lifetime, transaction and resource checks. Its evidence is
maintained in [tests/rankn_i64_binary](../../../tests/rankn_i64_binary/).

## Source composition and ownership

The fixed parent is the 1,353-function I64 reduction source
`ce381ac5bf9ffcbcc55b91bd6de2d094d6bd2ee1acf8aa19d4fcfdd833764899`.
The portable composer reconstructs it using its pinned composer, then checks
the entire parent before making one declared replacement: the outer `command`
dispatcher routes opcode 149 and otherwise calls an exact renamed copy of its
previous body. All **1,352 other complete parent functions remain byte-identical**,
including opcode 147, opcode 148 and all legacy rank guards.

Twelve complete functions are appended. Removing them and restoring the old
dispatcher exactly reconstructs the whole 1353 source. The parent composition
chain also retains its complete 1347→1346 and 1347→1317 inverse checks.
The [source-admission receipt](evidence/source-admission.json) binds all direct
and transitive inputs to their actual byte hashes.

Both published helpers are copied unchanged:

| Helper | Published source | Fixed SHA-256 |
| --- | --- | --- |
| `rankn_checked_broadcast_offset` | [iterator.hepta](../tensor_rankn_broadcast_iterator_v1/iterator.hepta) | `04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa` |
| `rankn_checked_broadcast_shape` | [shape.hepta](../tensor_rankn_broadcast_shape_v1/shape.hepta), commit `025f8037bace12e05ae5faef479223f28805c867` | `dfee16b7a0338bf7b62e540832a3a64ab4b76d2e9530c11007b299edcdc89403` |

The shape helper checks every right-aligned axis before writing any output
dimension. The caller supplies separately allocated geometry, checks empty
dimensions before multiplying the element count, and checks every canonical
C stride against signed 64-bit range. Thus an empty result still has validated
shape compatibility and representable strides.

The result is constructed with `rankn_make_descriptor`. Ranks 0–4 keep the
existing inline ABI and release their temporary geometry hold. Ranks 5–64 use
their own registered geometry hold and Storage. Data Storage and Version are
fresh at every rank, including empty results; the output Version starts at 0.
The input descriptors, private geometry, data Storage, reference counts and
Versions are not modified or retained as operation edges.

For each nonempty logical output index, the fill loop computes separate
checked offsets into the two live input Storage spans. The spans use actual
Storage byte length minus each descriptor's byte offset, divided by eight.
An offset must be admitted before either input is read. The result is written
only into its new dense allocation. Empty results bypass the read/write loop.

## Explicit output-layout scope

This opcode specifies a fresh C-contiguous result, offset 0. It requires
reference evidence to keep both the original PyTorch operator's output strides
and a separately recorded explicit C-contiguous conversion. A numerical match
after that conversion does not establish default TensorIterator output-stride
parity.

The legacy four-axis preserve-format algorithm reads inline dimensions and
packs the axis order into a single u64 using eight bits per axis. Supporting
64 axes in that algorithm requires changing its representation and consumers.
This increment supplies the explicit C-output interface without changing those
older algorithms or their admission rules.

Other finite limits remain the same: dtype 2 only, no gradient state, rank at
most 64, admitted nonnegative input strides, at most 16,777,216 nonempty output
elements and the existing runtime resource bounds. Shape mismatch and output
geometry overflow produce status 2; empty tensors are supported. The request
does not expose division, scalar promotion, alpha, in-place writes or an out
argument.

## Reproduce the complete build

Use CPython 3.12 with assertions enabled and the fixed native tools:

| Tool | SHA-256 |
| --- | --- |
| `stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| `stack-linker-session` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

Run from the repository root with new output directories:

```sh
i64_binary_output=/absolute/path/to/new-i64-binary-build
i64_binary_compiler=/absolute/path/to/stack-module-compiler
i64_binary_linker=/absolute/path/to/stack-linker-session
i64_binary_builder=tools/current_runtime/integrated_is_set_to1317_v1

python3.12 -I -S -B tools/current_runtime/rankn_i64_binary_v1/compose.py \
  --output "$i64_binary_output/composed"

python3.12 -I -S -B "$i64_binary_builder/partition_portable.py" \
  --runtime "$i64_binary_output/composed/aggregate.hepta" \
  --rng "$i64_binary_builder/rng03.hepta" \
  --owners "$i64_binary_builder/owners.hepta" \
  --name rankn-i64-binary1365-v1 --prefix rankn_i64_binary1365 \
  --output "$i64_binary_output/source"

python3.12 -I -S -B "$i64_binary_builder/build_portable.py" \
  --manifest "$i64_binary_output/source/manifest.json" \
  --source-root "$i64_binary_output/source" \
  --compiler "$i64_binary_compiler" --linker "$i64_binary_linker" \
  --output "$i64_binary_output/native"
```

The builder keeps every actual compiler input, object, stderr, exit status and
link transaction. It uses the unchanged 120-second child timeout, 16-parameter
block limit and 8 MiB stack limit. This package stores complete bodies and a
portable composer instead of a second uncompressed aggregate.

## Actual verification and preserved failure

| Check | Observed result |
| --- | --- |
| Complete parent reconstruction and 1365→1353 inverse | PASS, [source receipt](evidence/source-admission.json) |
| Complete parent body invariance | 1,352 unchanged bodies; old dispatcher copied exactly |
| Published shape and offset helpers | Exact pinned bytes unchanged |
| Complete partition | PASS, [partition receipt](evidence/partition.json), 26 units |
| Cold native compilation and link | PASS, [build receipt](evidence/cold-build.json), 26 fresh objects |
| Required native stack | 166,656 bytes including the unchanged 4,096-byte reserve |
| Original-parent opcode control | PASS, all three valid 149 actions return status 4 on the exact 1353 image |
| Count and empty-stride boundary controls | PASS, all three actions over three boundary fixtures; 42 frames |
| Independent numerical and ownership gate | PASS, 2,401 fixtures, 7,203 calls, 7,599 frames and 78 clean native processes |
| Alias lifetime and transaction chains | Eight lifecycle cases, three positive request-local chains and eight late rollback cases passed |
| Actual resource pressure and recovery | 128 MiB result allocation refused under a 56 MiB address-space limit, followed by successful scalar add/sub/mul |

The independent gate compared 254,444,736 Owner bytes on refused transactions
and 11,883,408 bytes during read-only operations. It retained each original
PyTorch result's geometry as well as its explicitly C-contiguous converted
geometry. **4,602 default PyTorch output strides differ from this opcode's
specified C layout**; that difference is recorded, not counted as default
TensorIterator layout parity. Numerical values and the explicit C output
geometry match the stated finite interface.

The first authored fill loop carried 19 block parameters. The unchanged
portable partitioner refused it before any native compiler process ran. Its
complete compressed aggregate, original fill body, composer, source-admission
receipt and actual failed process output are preserved in
[failures/source-v1](evidence/failures/source-v1/).

The repair carries the output node through the loop and reloads its fresh
descriptor fields at their consumers. This reduces the maximum to 16 without
changing the fixed limit. The [repair proof](evidence/parameter-repair.json)
shows that only `rankn_i64_binary_fill` changed between those two complete
1365-function candidates; the other 1,364 bodies are byte-identical. The first
actual cold compiler run and link of the repaired source both passed.

The [parent-control receipt](evidence/parent-control.json) records a rank-64
I64 operand and a rank-0 I64 operand on the original 1353 executable. All three
valid 149 actions refuse with status 4; 2,097,072 Owner bytes are compared for
complete transaction rollback. Both inputs remain readable with unchanged
values, and 1,398,048 Owner bytes are compared across the read-only reads.
All nine frames, compressed observed Owners and exact executed Python inputs
are retained in [parent-control-evidence.tar.gz](evidence/parent-control-evidence.tar.gz),
with a [member index](evidence/parent-control-archive.json). Reproduce it with
`parent_control.py --binary PARENT --build-report PARENT_BUILD --output NEW_DIR`.

The separate [geometry-control receipt](evidence/geometry-control.json) proves
three protocol boundaries for all three actions. Shapes `(4096, 1)` and
`(1, 4097)` each have valid small Storage with zero strides, but their broadcast
element count exceeds the explicit limit and is refused with status 2.
The empty shape `(0, 262144, 262144, 262144, 262144)` is also refused because its
first canonical C stride would be 2^72. Moving the zero to the last axis gives
representable strides `(2^54, 2^36, 2^18, 1, 1)` and succeeds with count 0.

Those controls compare 4,194,144 Owner bytes across six complete rollbacks and
12,582,432 bytes across read-only operations. Each successful empty output has
fresh, then reclaimed, Tensor/Storage/Version/geometry ownership; both inputs'
complete owned regions remain byte-identical. These are explicit protocol
boundary checks and are reported separately from the actual Torch numerical
matrix. The complete 42-frame observations and executed scripts are in
[geometry-control-evidence.tar.gz](evidence/geometry-control-evidence.tar.gz),
with its [member index](evidence/geometry-control-archive.json). Reproduce with
`geometry_control.py --binary CANDIDATE --build-report BUILD --output NEW_DIR`.

Source SHA-256:
`2240e7d0100a660013a7783aacdfd9800e24a79992357b0b7777e2d486b4e4b4`.
ELF SHA-256:
`5cb37c7ffb1eac55cf3bc20ab21642ac51b2ff1a81193ddeb2fce136c3cfac63`.

Whole-PyTorch rewrite completion and full upstream operator contract
qualification remain false. The qualification boundary is the explicit
opcode-149 interface above.
