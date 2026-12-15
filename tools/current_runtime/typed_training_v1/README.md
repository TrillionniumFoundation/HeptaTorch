# Complete typed training application build

`build.py` reconstructs the guarded2191 application, adds native typed SGD at opcode229, adds IEEE arithmetic, repairs read-only typed-view queries, and cold-compiles the resulting whole HIA application. The current final source has2203 functions. Every composition checks its exact whole parent and a complete parent inverse.

```sh
python3 -I -S -B tools/current_runtime/typed_training_v1/build.py \
  --compiler "$HIA_COMPILER" --linker "$HIA_LINKER32" \
  --output "$TRAINING_BUILD"
```

The default reconstructs the unified parent through its existing source constructors. `--source2019`, `--source2077`, `--original1572` and `--ca-bundle` are forwarded to that reconstruction. An existing exact guarded2191 source can instead be supplied with `--unified-source`; this mode is recorded explicitly and does not claim to rebuild the parent constructors.

The coordinator binds its own files, all declared stage input maps, upstream headers and licenses, the complete generated source stages, the native compiler/linker and all40 compilation units. It rechecks those reported inputs after the final native build. It does not claim automatic discovery of every transitive dependency in older parent constructors. Each subprocess retains its complete stdout, stderr, exit code and command. Failure writes a failure report and propagates a nonzero exit.

## Observed coordinator validation

The first actual run used the exact guarded2191 source mode. It recomposed all three stages and cold-compiled40 units with41 native compiler/linker processes. Its whole final executable was byte-identical to the independently built read-only2203 executable:

| Item | SHA-256 |
| --- | --- |
| Complete final source | `527eb76939c166d30f565ebe4144742f6f0559e1f0d1780783b4533ce1b9437a` |
| Complete8,380,416-byte native executable | `35d5cf34d515a5c0bf8c6580bc44aeb51fb28c38a884b480e77ff3b5504857e5` |

All75 reported inputs were unchanged at completion. A separate actual negative run supplied the2203 source where the guarded2191 parent is required; the coordinator rejected it before composition or native output, with exit1. `observed-build.json` records these results.

This package reports build results. Numerical compatibility is determined separately by `tests/typed_sgd_v1` using actual pinned Torch observations and complete Owner checks. Empty-tensor support and the final complete120-case training gate remain separate pending work at this revision. The functional step has no owned optimizer state, momentum, weight decay, foreach or fused API implementation.
