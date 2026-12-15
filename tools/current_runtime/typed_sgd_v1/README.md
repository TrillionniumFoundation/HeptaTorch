# Typed functional SGD: native opcode 228

**Retired wire candidate:** opcode228 is allocated to `rankn_roll_v1`. This directory retains the original, unqualified r1/r2 development source and observations. New builds must use `../typed_sgd229_v1/`, whose request and response opcode is229 and which has no228 compatibility alias. Do not compose this retired candidate with roll. The historical build instructions below describe only this archived candidate.

This bounded development stage connects a Half/BF16 leaf's existing opcode220/221 gradient binding to a native parameter update. It leaves the original owned-SGD opcodes71-79 and their F32 domain unchanged. It creates no optimizer object or momentum state.

**Current status:** r2 source admission and a full cold native build succeeded. No r2 runtime validation result was observed before the local execution host disconnected. The r1 runtime test exposed a response-opcode error; r2 adds the correct opcode228 emitter. These records are in `local-cold-build.json`. Compilation is not reported as a successful SGD differential.

## Protocol and domain

The eight command words are:

```text
(228, 1, 1, public_parameter_token, lr_binary32_bits, 0, 0, 0)
```

A defined-gradient update returns value1 with an empty payload. An absent gradient returns value0 and leaves the entire Owner unchanged, including the autograd-family header. Errors use the existing whole-frame transaction rollback. The three reserved words must be zero, and the learning-rate word's upper32 bits must be zero.

| Property | Admitted domain |
| --- | --- |
| Parameter dtype | 5=Half, 6=BFloat16 |
| Parameter rank | 5 through64 |
| Parameter geometry | Dense contiguous leaf, offset0, complete independently owned parameter Storage |
| Number of elements | 1 through262144 |
| Gradient | Existing validated same-shape/dtype private gradient binding in family220 |
| Family | Family220 updates; neutral family0 may skip an absent gradient; family217 refuses status7 |
| Learning rate | Nonnegative finite binary32, also signed negative zero; its target-dtype coefficient must remain finite for an update |
| Numeric data | Every parameter and gradient raw16 word must be finite before any parameter write |
| Mutation | Parameter Storage bytes and its shared Version only; Version advances exactly once |
| Reference arithmetic | Fixed CPU AVX2 dispatch, one reference thread |

Shape, public/private ownership, complete gradient binding, version capacity, learning rate and every raw parameter/gradient value are checked before the update writes Storage. A successful overflow may produce infinity; such a result is outside the next finite-input update's domain. Empty tensors, nonfinite-input updates, mixed autograd families, momentum, dampening, weight decay, maximize, foreach/fused variants and retained optimizer-state management remain outside this stage. Unsupported-domain refusals must remain separate from Torch-compatibility passes.

Aliases retain the same Tensor, Storage and Version identities. Their shared Version changes with the parameter; existing saved-version records are not rewritten. Current and published gradients are neither mutated nor rebound.

## Arithmetic and primary sources

The pinned Torch implementation calls `parameter.add_(gradient, alpha=-lr)`. Its CPU-generated kernel converts alpha to the parameter dtype. For a contiguous run, each complete32-element prefix block uses vector F32 fused multiply-add and one final typed rounding. The scalar tail performs a typed-rounded multiplication followed by a typed-rounded addition.

The HIA implementation follows these separate paths. It calls existing native HIA numeric helpers; no Torch operator, Python tensor calculation or external runtime implementation is used to produce native results.

`upstream-source-lock.json` binds eight complete upstream files at PyTorch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, including SGD, ufunc generation, CPU loop structure, vector arithmetic and Half/BF16 scalar operators. Their license is retained.

## Complete source composition

The exact parent is the guarded2191 source:

- Parent SHA-256: `e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d`.
- r2 composed source: 6,850,721 bytes,2198 functions, SHA-256 `8f069e3222b7abc0060feeb88b09f4bf70efb21bb9889bd2388dd933165b895d`.
- Complete new HIA kernels: 12,466 bytes, SHA-256 `1d9099ecc502b8a6e0deb79341ecae510a08e18e2c29a0a0e33135cfb4bcb16a`.

The composer replaces only the top command router, retains its whole previous body as a named alias, and adds six new HIA helpers. Every other2,190 parent function remains byte-identical. The complete inverse reconstructs every parent byte, not only selected functions. The checked-in HIA must equal `emit.build()`; composition does not regenerate repository files.

## Independent CI build

Use the already completed unified build's exact `native/runtime.hepta` and its pinned compiler/linker. Choose a fresh output directory. The following environment variables denote those existing paths:

```sh
python3 -I -S -B tools/current_runtime/typed_sgd_v1/compose.py \
  --parent "$UNIFIED_BUILD/native/runtime.hepta" \
  --output "$SGD_BUILD/composed"

python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime "$SGD_BUILD/composed/aggregate.hepta" \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name typed-sgd2198-r2 --prefix hiatyped_sgd --output "$SGD_BUILD/source"

python3 -I -S -B tools/current_runtime/linker_input32_v1/portable.py \
  --manifest "$SGD_BUILD/source/manifest.json" --source-root "$SGD_BUILD/source" \
  --compiler "$HIA_COMPILER" --linker "$HIA_LINKER" --output "$SGD_BUILD/native"
```

The observed cold build used40 units and41 native processes. Its8,364,032-byte ELF SHA-256 is `b9a54684f54c0211fd4e74aa3a1694c080b4bee11e6c62ab2bf77667cdb23022`, leaving24,576 bytes under the existing8MiB image bound. No object reuse or artificial capacity bypass was used.

The separately maintained `tests/typed_sgd_v1` package supplies the actual Torch oracle and strict native Owner checks. Its finite/nonempty selection must be labelled as that subset; it does not establish all120 cases. The saved source-admission excerpt contains only fields actually observed before disconnection. Complete original local reports are not claimed recovered. The complete HIA kernel was recovered to its original cold-built SHA-256 from retained authoring fragments; the Python author was reassembled without claiming its old file-byte identity.
