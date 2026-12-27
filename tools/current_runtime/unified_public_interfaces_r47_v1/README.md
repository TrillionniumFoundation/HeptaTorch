# Unified default, graph and backward-error interfaces

This source increment composes the two complete fourteen-file Python transport clients against the recorded 822e native build. Tensor computation continues through the native protocol.

The composition preserves the default rank-N int64 binary-operation and alpha paths, the canonical owned-graph interface, the legacy and owned ToCopyBackward0 type-25 mappings, and the current saved storage-offset None representation. ToCopyBackward0 has one class definition. The matching interface retains the published high-rank float64 backward seed diagnostics; the canonical interface now translates the same actual native status-2 rejections using native metadata, with shape mismatch taking precedence over complex dtype mismatch.

All twenty-eight source files have a complete forward and inverse reconstruction. Applying the integer changes before or after the graph changes gives identical files. The canonical error branch has 320 independent control checks, and its diagnostic expressions are compared directly with the matching implementation. The unchanged graph verifier also checks all 63 encoder cases.

Run the declared command from the repository root with a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/unified_public_interfaces_r47_v1/materialize.py --output /tmp/heptatorch-unified-public-clients
```

The command reconstructs both complete client directories, re-executes the composition, checks the whole inverse proof, verifies the two recorded successful static jobs and their full request/output/exit records, and emits MATERIALIZATION_REPORT.json. It uses only the files in this package. It does not invoke the compiler, native runtime, or Torch.

This package covers interface source composition. The HIA source tree and native binary are identified by their recorded pins and are not reconstructed here. The original 3043-case, 1208-case and 2582-case actual native qualifications are separate work; none is inferred from static checks. The default development profile and cumulative SOURCE/PyTorch acceptance remain unchanged.
