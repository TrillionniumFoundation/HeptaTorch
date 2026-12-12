# Native HIA rank-N I64 comparisons

Opcode **153** adds `eq`, `ne`, `lt`, `le`, `gt` and `ge` for rank 0–64 I64
inputs with broadcasting and fresh Bool outputs. All numerical execution is
native HIA compiled to the static x86-64 image. The Python files construct and
verify sources, collect an independent Torch reference, or observe native
execution. They do not substitute for the HIA runtime.

The [protocol](PROTOCOL.md) defines dtype, rank, output layout, error precedence
and the inherited 16,777,216-element bound. Comparisons preserve exact signed
I64 ordering. Bool output storage uses one byte per element; empty permuted
strides use Bool item size instead of the I64 size.

## Exact source and observed execution

| Identity | SHA-256 |
| --- | --- |
| Complete 1,409-function parent | `5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c` |
| Complete 1,421-function candidate | `62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4` |
| Actual executed ELF | `67dda91667b66ba72a978cd53efe4b65399eb941e884afbd602a5b17ce007867` |
| Complete fixed Torch observations | `fe1fdb0fd776f03fd2b5cd0f6585942c6c01e2fe594aaadb04805374a322ba64` |

The source composer preserves all 1,408 other complete parent bodies and
verifies the complete candidate-to-parent byte inverse. Twelve appended HIA
functions provide the dispatcher, signed comparison, Bool storage and layout
paths. A recovered complete cold build contains all 27 objects and the exact
compiler/linker inputs, outputs, process receipts and static ELF.

The original execution and fixed `2.15.0+cpu` Torch reference were recovered from
previous work. **This publication independently re-read those original records;
it does not present them as newly executed in this continuation.** The complete
matrix has 2,566 input pairs and 15,396 reference calls: 15,012 successful
comparisons and 384 incompatible-broadcast errors. The original 82 native
processes produced 8,491 frames. Independent replay covers every frame,
15,090 successful comparisons including lifecycle and chained-result cases,
25,338 logical reads, 728 refused transactions, 179 full physical matrix
observations and 12 ownership lifecycle cases. It checks 508,889,472 bytes of
complete transaction rollback and 17,475,600 bytes of read-only Owner snapshots.

The 9,954 reported stride differences compare Torch's **default output with a
C-contiguous layout**. They are not native-versus-Torch mismatches: the native
result is checked against Torch's actual default shape, strides and physical
bytes. Eight mutations of actual recorded responses/commands are rejected by
the independent reader, including Bool values, dtype, strides, ownership,
opcode, action and reserved fields.

This continuation also executes a **new real resource gate** on that exact ELF.
With a measured 24 MiB address-space limit, six rank-64 comparisons requesting a
16 MiB Bool output return allocation status 3, preserve all 4,194,144 bytes of
committed Owner snapshots and leave no geometry owners. The same process then
successfully executes six small rank-64 comparisons against the original fixed
reference and releases every result. All 11 frames independently replay.
The earlier oversized and too-low-memory probe failures are retained as probe
design failures, with their original streams; the production HIA was unchanged.

All original matrix, reference, build and new resource records are in the
[complete recovery packet](../../../evidence/rankn-i64-compare-recovered-20261212/README.md).
The old matrix report's `allocation_pressure_gate_complete=false` is preserved;
the new resource report is a separate, candidate-bound supplement.

## Rebuild

Use fresh directories and the compiler/linker identities recorded in the packet:

```sh
compare_output=/absolute/path/to/new-compare-build
compare_builder=tools/current_runtime/integrated_is_set_to1317_v1
python3.12 -I -S -B tools/current_runtime/rankn_i64_compare_v1/compose.py \
  --output "$compare_output/composed"
python3.12 -I -S -B "$compare_builder/partition_portable.py" \
  --runtime "$compare_output/composed/aggregate.hepta" \
  --rng "$compare_builder/rng03.hepta" --owners "$compare_builder/owners.hepta" \
  --name rankn-i64-compare1421-v1 --prefix rankn_i64_compare1421 \
  --output "$compare_output/source"
python3.12 -I -S -B "$compare_builder/build_portable.py" \
  --manifest "$compare_output/source/manifest.json" \
  --source-root "$compare_output/source" \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output "$compare_output/native"
```

The [test entry points](../../../tests/rankn_i64_compare/README.md) separate
reference collection, native execution, independent matrix replay and actual
resource execution. Fresh builds or later integrated sources need their own
runtime qualification. This result does not close the complete PyTorch operator
schema: floating/mixed dtypes, accelerator execution, general dispatcher,
frontends, unrestricted size domains and whole-system contracts remain open.
