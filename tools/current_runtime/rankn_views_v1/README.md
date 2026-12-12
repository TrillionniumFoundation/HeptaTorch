# Native rank-N transpose and permute

This independent profile adds opcode 159 to the complete kernels1466 HIA
runtime. It implements CPU `transpose` and `permute` for ranks 0–64 and F32,
Bool, I64, F64, F16 and BF16, with no autograd. The result has a fresh Tensor
descriptor, reordered shape/strides, shared data Storage and Version, and a
retained original root. Higher-rank results own private geometry. Chained views
retain the original root directly; they do not retain intermediate views.

This delivery contains the complete implementation, a reproducible standalone
build entry point, a strict native build reader, the frozen actual-PyTorch
reference, and a completed native qualification of that finite population.
The [complete retained native records](../../../evidence/rankn-views1477-native-20261212/README.md)
include the fresh cold build, full matrix, lifetime and transaction observations,
resource controls, and interoperability with existing kernels. Full PyTorch
coverage remains open. The existing kernels1466 profile and current default
remain unchanged.

## Source and reference status

The implementation consists of 1,477 HIA functions. The composer preserves
1,461 complete parent function bodies byte for byte, changes five complete
bodies, and adds eleven functions. Reversing those changes and removing the
additions reconstructs the complete frozen 1,466-function parent, including
bytes outside function bodies. The standalone source gate also checks the
complete 28-unit partition and fixed manifest.

The [retained source gate](../../../evidence/rankn-views1477-source-20261212/README.md)
was executed again after recovery. It passed the complete parent inverse,
1,477-function population and 28-unit source admission. This gate does not
execute a native runtime.

The retained [actual-PyTorch reference](../../../tests/rankn_views/evidence/reference-archive.json)
contains 1,732 detached input fixtures and 98,682 calls: 71,124 successful views
and 27,558 recorded exceptions. Every successful result was observed without
detaching it and has `_is_view=True`, the original input as `_base`, and shared
Storage/Version. The population includes scalar and empty inputs, same-axis
transposes and identity permutations. It does not cover views of existing
views; root-flattening needs a separate reference population.

An execution-host reset removed an earlier unarchived native run. That missing
run contributes no retained qualification. A new durable cold build reproduced
the fixed source, all 28 objects, partition manifest and native ELF; the strict
reader checked all 29 process records and their complete streams. The fresh
native matrix then passed all 98,682 reference calls in 109 processes, with
36,327 frames and 65,508 whole-Owner observations. Independent pure replay
verified every original request and physical observation, including
23,938,978,720 bytes of whole-Owner rollback evidence.

The separate literal controls cover 36 view chains, 83 protocol refusals,
12 actual restricted-address-space refusals and identical-request recoveries
in the same processes. A separate literal interoperability population passes
330 existing-kernel results using genuine views after the original root's
public release. These two populations use independent literal expectations;
their view-chain claims are separate from the detached-input PyTorch matrix.

The exact source profile remains frozen, including its original
`runtime_qualified: false` and `full_pytorch_rewrite_complete: false` fields.
The new [finite qualification record](../../../evidence/rankn-views1477-native-20261212/qualification.json)
binds the actual cold image and complete retained executions without changing
the profile identity or broadening the implementation's supported scope.

## Reproduce the source gate or cold build

From the repository root, use a new output directory:

```sh
python -I -S -B tools/current_runtime/rankn_views_v1/build.py \
  --check-only --output /tmp/heptatorch-views-source-check
```

For a cold native build, provide the pinned native tools:

```sh
python -I -S -B tools/current_runtime/rankn_views_v1/build.py \
  --output /tmp/heptatorch-views-cold \
  --compiler /path/to/stack-module-compiler \
  --linker /path/to/stack-linker-session
```

The tool SHA-256 identities are enforced by `build.py`. All 28 objects must be
compiled from the complete source; reused objects are refused. The separate
[build reader](../../../tests/rankn_views/build_binding.py) binds the complete
aggregate, manifest, 28 compiler request/object pairs, reconstructed linker
request, resulting ELF, and every process stream and exit status.

| Reproducibility target | SHA-256 |
| --- | --- |
| Complete kernels1466 parent | `d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180` |
| Complete views1477 source | `6ca6dac2d4faf1a5c9728aff19d7f3158f5368608dad188be9014e1b146491ac` |
| Partition manifest | `96389fbc86fce323e55dc0a3cf801ea5695cbc6f71b86caee20191c3773f6fca` |
| Native ELF target | `f31fca2deb4c2b948af39411b4ca1e1cafb6868f6d69be0070fc20c13980ec53` |

## Protocol and lifetime semantics

The [protocol](PROTOCOL.md) defines command layout, dimension normalization,
payload validation, refusal status and ownership fields. Identity operations
still return a distinct genuine view. Releasing the source's public reference
revokes public lookup, while dependent views retain the root descriptor and its
geometry. Releasing the final view permits reclamation.

Query word 11 reports the original root's actual Tensor handle. This value is
a non-owning diagnostic identity: reading it does not grant or renew public
lookup access. Native replay must also bind the physical root node/incarnation,
root geometry, shared Storage/Version and retained-reference counts.

Autograd, sparse/quantized/complex tensors, devices, distributed execution,
negative strides and the encoded large-empty-offset ABI remain outside this
profile. The documented geometry/resource limits and inherited transaction
admission still apply.
