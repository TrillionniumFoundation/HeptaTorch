# Native-backed ParameterList and ParameterDict

This increment adds `heptatorch.nn.ParameterList` and
`heptatorch.nn.ParameterDict` on the existing Parameter and Module runtime.
Tensor conversion and all numerical execution continue through native HIA.
The ten previous `nn.py` classes and all other binding modules are unchanged.

The frozen comparison passed **136 API cases and eight Tensor/gradient cases**
against one fixed Torch 2.15.0+cpu reference: **6,758 exact normalized-field
comparisons, zero differences**. The two complete native captures contain 16
clean sessions and 2,664 request/response frames. The first candidate's actual
135/136 API result is preserved and reproduced as an expected failing
comparison; the final local correction passes the same frozen population.

## Use

```python
import heptatorch as ht

# Existing Tensor values are converted through nn.Parameter.
parameters = ht.nn.ParameterList([weight, bias])
named = ht.nn.ParameterDict({"weight": weight, "bias": bias})
parameters.append(existing_parameter)
named.update([("tied", existing_parameter)])
```

Plain mappings supplied to ParameterDict are merged in sorted key order.
Ordered mappings and pair iterables retain their order. Slices and copied
registries share existing Parameter objects. `keys()` returns a live view;
`items()` and `values()` return generators. Partial update failures retain
the original successful prefix and registration bookkeeping, as observed
in the fixed upstream implementation.

## Reproduce the complete saved result

From a clean checkout, choose a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/nn_parameter_containers_v1/run.py \
  --output /tmp/heptatorch-parameter-containers-review
```

The standard-library-only entry checks every public file, restores every
original with its complete bytes and mode, replays both whole-file source
inverses, independently recovers all six Torch producer originals from the
full recorded SDK, and consumes every saved request and response through the
original encoder/parser. It reruns the original failed comparison and the
final passing comparison. This default mode executes neither Torch nor a
native tensor process and does not require an installed Torch wheel.

To perform one additional native capture, supply the exact compatible image:

```sh
python3 -I -S -B tools/current_runtime/nn_parameter_containers_v1/run.py \
  --output /tmp/heptatorch-parameter-containers-live \
  --image /path/to/heptatorch
```

The image must be 14,041,088 bytes with SHA256
`a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2`.
The original build report and manifest are archived; the ELF is an external
pinned input. No compiler run is needed for the default complete-record
reproduction. Additional capture creates new physical records and does not
transfer the old physical identities.

## Source and failure boundary

`source/nn.py` is the 30,446-byte final module,
SHA256 `034362afb664cfb9100533a1e17b59d4e1ec4ee008b426d04ce63c57e88e4049`.
`source/nn.before.py` and `source/production.patch` expose its whole-file
change from the fixed ModuleDict baseline. Complete materializers, initial
and final source, request/response streams, transport terminals, fixed
upstream source and LICENSE, Torch environment observations, and derivations
are in the archive.

The first failure concerned a ParameterDict child-module value whose key
shadows the `update` class method. The upstream Module assignment branch
writes its child registry directly; the existing project Module goes through
`add_module`, which adds a name rejection. The final helper supplies the
upstream child-registration branch only for the new ParameterDict path and
retains the project's acyclic restriction. **General Module assignment of a
child with a class-method name remains an open difference.** This finite
container result does not claim that the unchanged Module is fully compatible.

The tested native Parameter conversion and gradient domain is F32/F64. CPU
representation strings, ordinary Python API behavior, shared state_dict
entries, explicit gradients and release are covered by the recorded finite
cases. Complex/integral trainable Parameters, global registration hooks,
devices, serialization and arbitrary user subclass behavior are not added.
The separate acyclic controls are the project's contract, not Torch parity.

The reference fixes Torch 2.15.0+cpu and git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; complete installation qualification
remains false. This package does not qualify source33, original35, the default
runtime, or a complete PyTorch rewrite. Upstream licensing is preserved in
`LICENSE.pytorch` and the complete restored upstream files.
