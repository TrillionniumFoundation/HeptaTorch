# Native HIA rank-N Tensor candidate

This candidate restores the complete existing 1,346-function rank-N Tensor draft
and repairs its contiguous-copy compilation failure. The corrected source has
1,347 HIA functions. All 26 native objects and the final Linux x86-64 executable
were built successfully with the existing fixed compiler, linker and stack limits.

## What changed

The original `rankn_copy_contiguous` calls in blocks `g28` and `g99` pass the same
mutable buffer as both mutable parameters of `rankn_copy_buffer_bytes`. The fixed
compiler rejects that source with exit code 2 and no object output. The new
`rankn_copy_same_buffer_bytes` helper receives one mutable buffer and performs the
same sequential byte loads and stores. Exactly those two calls use the new helper.

The original failure is preserved. The same compiler reproduced it locally, then
compiled both the new helper and the complete corrected copy function. The full
candidate also completed its own cold build. The other 1,345 complete draft
function bodies are unchanged. Arithmetic, allocations, geometry ownership,
reference counts, protocol dispatch and transaction rollback are preserved.

`compose.py` reconstructs the exact original draft from the fixed 1,317-function
parent and the complete original before/after/added bodies. It checks every
original input hash, the entire draft hash, both complete parent inverses, the
exact two call replacements, and the new helper's derivation from the original
byte-copy loop. It does not execute the original absolute-path authoring scripts.
The 4.4 MB aggregate is generated into a new output directory instead of stored
as another tracked copy.

## Implementation scope

The restored draft adds version 1 of opcode 147 for constructing, inspecting,
reading, copying, aliasing and releasing no-gradient CPU tensors of ranks 0–64.
Public dtype codes are 0, 1, 2, 4, 5 and 6. The complete original wire contract
and bounds are preserved in [PROTOCOL.md](original/PROTOCOL.md).

Ranks 0–4 keep the existing inline descriptor representation. Higher ranks use
an independently owned geometry allocation, bound to the descriptor and its
creation incarnation. Data aliases acquire separate geometry allocations while
sharing Storage and Version. Existing legacy Tensor gateways reject ranks above
4; the new command performs its own complete geometry validation. The source
includes forward and reverse geometry ownership checks and transactional release.

The same-buffer helper is an internal forward copy, not an overlap-aware memmove.
Its two callers copy into freshly allocated destination geometry or tensor data.
Empty tensor copies skip element addressing. The rank-N draft excludes encoded
high-bit and large-empty-view offsets; the older F64 empty-offset ABI remains in
the unchanged legacy implementation. This increment does not add general rank-N
autograd, reductions, accelerators or `channels_last_3d` execution.

## Reproduce the complete build

Use CPython 3.12 with assertions enabled. Supply the existing fixed native tools:

| Tool | SHA-256 |
| --- | --- |
| `stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| `stack-linker-session` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

From the repository root, substitute absolute paths below. All three output
directories must be new.

```sh
rankn_output=/absolute/path/to/new-rankn-build
rankn_compiler=/absolute/path/to/stack-module-compiler
rankn_linker=/absolute/path/to/stack-linker-session
rankn_parent=tools/current_runtime/integrated_is_set_to1317_v1

python3.12 -I -S -B tools/current_runtime/rankn_tensor_v1/compose.py \
  --output "$rankn_output/composed"

python3.12 -I -S -B "$rankn_parent/partition_portable.py" \
  --runtime "$rankn_output/composed/aggregate.hepta" \
  --rng "$rankn_parent/rng03.hepta" --owners "$rankn_parent/owners.hepta" \
  --name rankn-tensor1347-copy-single-owner --prefix rankn1347 \
  --output "$rankn_output/source"

python3.12 -I -S -B "$rankn_parent/build_portable.py" \
  --manifest "$rankn_output/source/manifest.json" \
  --source-root "$rankn_output/source" \
  --compiler "$rankn_compiler" --linker "$rankn_linker" \
  --output "$rankn_output/native"
```

The executable is `native/heptatorch`; `native/build.json` records every source,
tool, object, native process exit and the final link. The builder retains the
120-second limit per native tool and the existing resource and stack limits.

For the isolated compiler regression:

```sh
python3.12 -I -S -B tools/current_runtime/rankn_tensor_v1/check_compile.py \
  --compiler "$rankn_compiler" --output "$rankn_output/compiler-regression"
```

## Actual evidence and remaining qualification

| Check | Recorded result |
| --- | --- |
| Complete source construction and both parent inverses | PASS, 1,347 functions; exactly two calls changed |
| Original isolated copy | Original compiler refusal reproduced: exit 2, zero object bytes |
| Single-buffer helper | Compiler exit 0; 2,768 object bytes |
| Corrected isolated copy plus helper | Compiler exit 0; 17,632 object bytes |
| Two complete cold builds | PASS; each builds 26 fresh objects; all source/object bytes and the 5,795,840-byte ELF match exactly |
| Legacy guard, cross-representation alias and global reset scope | PASS; 36 native sessions, 314 frames, with successful inline controls for every tested legacy refusal |
| Independent pinned Torch and physical Owner matrix | PASS; all 1,656 cases, 25,019 frames and 35,123 Owner observations on this exact image |
| Actual allocation exhaustion and reuse | PASS at 56 MiB; 408 frames, two OOM refusals, 130 stale handles; full capacity recovers after non-LIFO release |
| Legacy numerical and autograd coexistence | PASS; three contexts, 423 frames, 1,494 assertions; 18 common observations identical |
| Complete original-runtime and PyTorch contracts | Separate required gates; the bounded component results do not qualify the whole runtime or API |

Source SHA-256:
`085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e`.
ELF SHA-256:
`5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260`.

The [combined evidence index](../../../evidence/rankn-native-tensor-20261212/README.md)
links the actual two-cold comparison, complete Tensor/reference records, resource
observations and legacy coexistence replay. The preliminary 24 MiB resource run
is preserved as a failed low-headroom observation; the passing fixed-limit gate
does not establish recovery under every possible memory limit.

The `evidence/` directory retains the actual source-admission, partition and
cold-build reports, the original cold-build failure, complete failing isolation
sources, and the new compiler-regression result. The native scope gate also
retains its complete transport and compressed observed Owners in
`native-scope-evidence.tar.gz`, its exact executed Python inputs, a member hash
index, and the original test-side reference-count expectation failure.
[REVIEW.md](REVIEW.md) records the allocation, release and legacy dispatch
review, including the distinction between implicit and external weak ownership.

Reproduce that scope gate after the complete build, with the repository's
`tests/rankn_tensor` test support present:

```sh
python3.12 -I -S -B tools/current_runtime/rankn_tensor_v1/scope_native.py \
  --binary "$rankn_output/native/heptatorch" \
  --build-report "$rankn_output/native/build.json" \
  --output "$rankn_output/native-scope"
```

This scope gate compares every committed Owner byte on refusals and read-only
queries. It is independent of the numerical Torch oracle and does not replace
the full original-runtime regression gate. The canonical 800 entry point
is unchanged. The fixed whole-PyTorch target remains 2,590 native declarations,
688 derivative entries and 17 system contracts; no full contract closes from
this build increment.
