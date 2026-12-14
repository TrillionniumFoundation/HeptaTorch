# Opcode 209 qualification

`cases.py` supplies literal inputs, not expected values. `base_cases.py` is a complete immutable copy of the original opcode 207 recipe producer, SHA256 `1a9f68fd7e9b49ca9e9c6fe62c9d126b7271e75e87a2c4eac896b378e08aaf30`.

The fixed population is 2860 cases: the original 1310 cases, 24 new geometries across four dtypes/four incoming layouts/four raw-bit patterns, two additional complete uint16 sweeps, and 12 additional input-overlap deferrals. The current admission expects 2836 successes and 24 refusals. All four exhaustive cases contribute 262144 incoming words. New cases include transposed and gapped bases, arbitrary singleton strides, rank 64, partial/disjoint storage domains, retained permutations, and empty geometries with overlap in the unused operand.

`reference.py` executes actual CPU Torch 2.15.0 autograd, using one thread and AVX2. It records both raw backward output and the explicitly canonical materialization `raw_gradient.contiguous().clone(memory_format=torch.contiguous_format)`. Sources and exact input storage are checked unchanged. `collect.py` runs that producer under the unchanged private-installation custodian before and after collection.

```sh
python -I -S -B tests/rankn_as_strided_vjp_geometry_v1/collect.py --prefix PRIVATE_PREFIX --copied-manifest COPY_MANIFEST --suite as_strided_vjp_geometry --output REFERENCE_ROOT
python -B tests/rankn_as_strided_vjp_geometry_v1/qualify.py --binary BUILD/native/heptatorch --build-report BUILD/native/build.json --reference REFERENCE_ROOT/as_strided_vjp_geometry --output NATIVE_REPORT
```

The native gate accepts a standalone or additive combined build, binds every new HIA body and complete opcode 209 dispatcher to the actually compiled runtime, and rechecks identities after execution. It compares exact raw outputs and metadata and checks complete live Tensor/Storage/Version/Buffer populations. Controls include malformed requests, invalid handles, mismatch refusals, noAD boundaries, aliased operands, late rollback after allocation and mutation, output mutation independence, and retained noncanonical bases after public-root release. The privately retained root is explicitly included in each ownership census. Four retained-base controls also compare against actual reference rows and retain the independent output after all inputs are released.

Wire requests/responses and per-check hashes are retained. Complete Owner bytes are checked during execution, but a complete Owner archive and offline replay are not claimed. These gates do not close overlap reductions, automatic graph history, resource-pressure coverage, or full PyTorch equivalence.

After the environment reset this suite and implementation were reconstructed. Current exact-source qualification is pending until fresh collector and native reports are produced. An interrupted earlier run is not a passing result.
