# Half/BFloat16 neg and square graphs on exact2914

This independent source layer keeps the complete 2914 parent (9,503,602 bytes,
SHA256 `78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e`).
Its first generated candidate has 2,927 functions, 9,550,634 bytes and SHA256
`73bb21cdf39bab108b964efa559e5424d919bd39c170e5701f69d19d5787b3f4`.

## Scope

The new branch supports the inherited strict rank0..4 owned F16/BF16 leaf and
clone-chain domain for public unary neg (internal operation6) and square
(operation16, graph51). Whole original numeric kernels are privately derived;
their only change is admission of a separately validated differentiable input.
The original neg/square/multiply kernels remain byte-identical public fallbacks.

New neg/square nodes preserve all84 descriptor words, independent Storage and
Version ownership, the original retained Tensor row and private gradient
binding. The original full clone structure is retained with explicit new graph
kind and Saved-state checks. Square retains its input Storage/Version through
the original record and Saved implementation. Every Saved version in the chain
is checked before gradient allocation. The square derivative uses the original
two-operation Half arithmetic sequence, with a same-dtype scalar2 and the
original element/layout/NaN rules.

The exact2914 incoming-gradient, leaf-copy, first retained-copy and later
retained-sum layouts stay unchanged. Neg and clone do not free nonexistent
Saved state. Square follows the full original Saved release and second-backward
refusal. Both original GC wrappers retain all existing lifetime predicates,
with the new strict unary graph kinds added to their former clone selection.
All seven replaced full bodies have complete declaration-only fallback aliases.

The seven changed functions are `unary`, `halfclone2806_node_valid`,
`halfclone2806_chain_check`, `halfclone2806_step`,
`halfclone2806_backward`, `tensor_row_release`, and
`dtype_original_graph_node_release`. No command, command_argument, binary,
f64ad function, original record, original arithmetic kernel, descriptor field
or public opcode is changed. The independent parent lacks opcode60028; this
module does not claim to contain the separate2925 mutation/lookup join.

## Complete source gate

```sh
python3 -I -S -B tools/current_runtime/lowrank_half_unary_ad2914_v1/compose.py \
  --parent /absolute/path/to/aggregate2914.hepta \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/fresh/source-output
```

The gate regenerates every full HIA body and whole original build-driver
inverse, checks all2,914 parent bytes through the complete source inverse,
binds the entire625-function current dependency closure and2,452-function parent
closure, executes the original whole SSA/block/ABI/DAG/u64-routing/read-only
checks and the original strict parser, and rejects five actual source
corruptions after rebinding each corrupted candidate's complete hash.

The original supervised source execution completed in9.163050681 seconds,
exit0, both streams reached EOF, stderr was empty, and no child remained.
This is source-only evidence. No native call or Torch observation was executed
by this source gate, and no numerical qualification is granted.

## Cold build

```sh
python3 -I -S -B tools/current_runtime/lowrank_half_unary_ad2914_v1/build.py \
  --repository /absolute/path/to/HeptaTorch \
  --parent /absolute/path/to/aggregate2914.hepta \
  --compiler /absolute/path/to/fixed-compiler \
  --linker-image16 /absolute/path/to/fixed-linker \
  --output /absolute/fresh/cold-output
```

The complete original image16 build driver is regenerated and inversely
checked. Fresh objects, complete native process streams, partition manifests,
stack/ABI checks and compiler/linker identities remain original. A native
result must be read from that actual build; this package does not predict
ELF identity or unit count. Full numerical/Owner validation remains pending.
