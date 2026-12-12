# Native HIA rank-N I64 reductions

This candidate adds four all-axis CPU I64 reductions for ranks 0–64: `sum`,
`prod`, `amin` and `amax`. They use the existing validated rank-N geometry and
checked logical-offset primitive, preserve the input, and allocate a fresh
rank-0 I64 result with independent Storage and Version. The complete wire
contract is in [PROTOCOL.md](PROTOCOL.md).

The complete **1,353-function** source has passed its own cold native build:
**26 fresh objects**, a **5,812,224-byte Linux x86-64 executable**, and the
existing fixed compiler, linker, process and stack limits. The independent
native gate also passed 1,263 fixtures and 5,052 reductions against actual
pinned PyTorch 2.15.0, including fresh-result ownership, input immutability,
alias lifetime and complete transaction rollback.

## Source and arithmetic

The fixed parent is the 1,347-function rank-N Tensor source
`085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e`.
The composer reconstructs that parent through its pinned portable composer,
including the parent's complete 1346 and 1317 inverse checks.

The only replaced parent function is the outer `command` dispatcher. It handles
opcode 148 and forwards all other requests to an exact renamed copy of the old
dispatcher. The other **1,346 complete parent bodies are byte-identical**,
including every opcode 147 implementation and legacy rank guard. Six complete
functions are added. Removing those functions and restoring the prior command
body reconstructs the entire exact parent.

`rankn_i64_reduce_tensor` reads actual Storage capacity, subtracts the validated
byte offset and uses `rankn_checked_linear_offset` for each logical element.
The loop does not allocate or write the input. Zero strides therefore repeat
the corresponding logical values correctly without materializing an expanded
tensor. Empty reductions branch before element addressing.

`rankn_i64_reduce_combine` uses HIA unsigned wrapping addition/multiplication
for modulo 2^64 integer results. For signed extrema, it flips the sign bit of
both operands before unsigned comparison; this orders the full I64 range
including `INT64_MIN` and `INT64_MAX` without subtraction overflow. Empty sum
and product use 0 and 1; empty extrema refuse with status 2.

After the read loop, `rankn_i64_reduce_scalar` reuses `rankn_make_descriptor` to
allocate a no-gradient scalar. Its temporary geometry allocation is released
by the existing inline-rank construction path. The final result has no retained
input edge and no shared data Storage or Version.

## Reproduce the complete build

Use CPython 3.12 with assertions enabled and the existing fixed native tools:

| Tool | SHA-256 |
| --- | --- |
| `stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| `stack-linker-session` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

From the repository root, use new output directories:

```sh
i64_reduce_output=/absolute/path/to/new-i64-reduce-build
i64_reduce_compiler=/absolute/path/to/stack-module-compiler
i64_reduce_linker=/absolute/path/to/stack-linker-session
i64_reduce_builder=tools/current_runtime/integrated_is_set_to1317_v1

python3.12 -I -S -B tools/current_runtime/rankn_i64_reduce_v1/compose.py \
  --output "$i64_reduce_output/composed"

python3.12 -I -S -B "$i64_reduce_builder/partition_portable.py" \
  --runtime "$i64_reduce_output/composed/aggregate.hepta" \
  --rng "$i64_reduce_builder/rng03.hepta" \
  --owners "$i64_reduce_builder/owners.hepta" \
  --name rankn-i64-reduce1353-v1 --prefix rankn_i64_reduce1353 \
  --output "$i64_reduce_output/source"

python3.12 -I -S -B "$i64_reduce_builder/build_portable.py" \
  --manifest "$i64_reduce_output/source/manifest.json" \
  --source-root "$i64_reduce_output/source" \
  --compiler "$i64_reduce_compiler" --linker "$i64_reduce_linker" \
  --output "$i64_reduce_output/native"
```

The builder retains every actual compilation input, object, process stream,
exit status and link transaction in its new output directory. It uses the
existing 120-second limit per child and the existing resource/stack checks.
The source package stores complete replacement/addition bodies and reconstructs
the 4.45 MB aggregate instead of checking in another large copy.

## Actual build evidence

| Check | Result |
| --- | --- |
| Exact 1347 parent reconstruction | PASS, through pinned parent composer |
| Complete 1353→1347 inverse | PASS |
| Unchanged parent bodies | 1,346 of 1,346 outside the declared dispatcher replacement |
| Opcode 147 and legacy guard preservation | Complete original bodies unchanged; prior dispatcher copied exactly |
| Cold compilation and link | PASS, 26 fresh objects, no reused objects |
| Required native stack | 165,680 bytes including the unchanged 4,096-byte reserve |
| Actual original-parent control | The exact 1,347-function image refuses all four valid opcode 148 actions with status 4 and complete rollback |
| Independent numerical and lifetime qualification | PASS; 1,263 fixtures, 5,052 reductions, 4,186 frames and 41 clean native exits |
| Alias lifetime and late transaction failures | Seven lifecycle cases and seven complete Owner rollback cases passed |
| Positive request-local reference chains | All four actions pass create 147 → reduce 148 → read 147 within a single packet; 12 total frames including release |

The independent gate compared 174,756,000 Owner bytes on refused transactions
and 10,485,360 bytes during read-only operations. Its actual Torch process,
native request/response, physical ownership and replay evidence is maintained
in [tests/rankn_i64_reduce](../../../tests/rankn_i64_reduce/README.md).
These counts qualify the stated finite operation contract.

The actual source-admission, partition and cold-build receipts are retained in
`evidence/`. The original-parent and positive-chain controls additionally retain
their complete native transport, compressed observed Owners and exact executed
Python inputs in `parent-control-evidence.tar.gz` and
`chain-control-evidence.tar.gz`. The former compares 2,796,096 Owner bytes on
four parent refusals; the latter proves successful request-local references,
fresh scalar ownership and complete final release. Each script accepts
`--binary`, `--build-report` and a new `--output` directory.

Source SHA-256:
`ce381ac5bf9ffcbcc55b91bd6de2d094d6bd2ee1acf8aa19d4fcfdd833764899`.
ELF SHA-256:
`2dd3f26d8c4137809cecc6127d9ceff8ad77ca92814f599b0fd274d8d3e2e94c`.

This increment implements the four stated no-gradient I64 operations. It does
not qualify entire PyTorch declarations, derivatives or system contracts; the
fixed whole-target closure claims remain unchanged.
