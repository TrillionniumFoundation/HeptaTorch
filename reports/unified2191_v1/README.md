# Unified native autograd and layouts

The current HIA application contains 2,191 functions, compiled as 40 fresh objects and one native link. One executable passes the complete integration populations below, including newly executed fixed PyTorch references.

The final native source is 6,837,493 bytes with SHA-256 `e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d`. The executable is 8,347,648 bytes with SHA-256 `7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18`.

## Native changes

The application combines the original 2,077-function Add/view-chain implementation with the corrected 2,071-function leaf/multilevel backward implementation. It preserves each family's validators and uses transactional session selection. A failed frame rolls back the entire Owner. A successful gradient query or clear with no binding leaves an unselected session unselected; a real graph or gradient publication commits the selection.

Expand, expand_as, repeat, tile and unfold execute in the same native image. Actual Torch comparison exposed 24 previously missed repeat/tile refusals for an empty dimension and the most negative signed factor. The correction reproduces the upstream SymInt conversion boundary in one HIA shape helper. A complete inverse proves that the other 2,190 functions are unchanged. The original 2,004-case population and expectations remain unchanged.

## Complete local integration

| Gate | Complete population | Reference and checks |
| --- | ---: | --- |
| Shared-leaf branching | 12 | Fresh actual Torch; 84 backwards and 108 whole-Owner rollbacks |
| IEEE Half/BFloat16 gradients | 52 | Fresh actual Torch; all 65,536 raw16 patterns for each tested opcode and dtype |
| Original finite backward successor | 284 | Frozen original recipes; 252 finite cases, 24 retained refusals, eight explicit nonfinite migrations |
| Session-family isolation | 8 | 48 no-binding get/clear checks, transactional selection and complete rollback |
| Live layout/backward interleaving | 6 | 42 backwards, 42 layout successes and 42 layout rollbacks |
| Original Add/view-chain native cases | 44 | All original native children compared with a fresh actual 30-case Torch capture |
| Expand and expand_as | 2,814 | 138 fixed cases and all 2,676 fresh actual reference cases |
| Repeat and tile | 2,004 | Complete fresh actual reference; no smoke limit |
| Empty-factor boundary | 432 | Fresh actual Torch; 288 successes and 144 complete refusal rollbacks |
| Unfold | 1,800 | Fresh actual Torch; 1,242 successes and 558 argument errors |
| Expand/repeat interaction | 36 | Complete retained integration population |

All native rows bind the exact executable above. Additional repeat controls cover 210 protocol refusals, 12 dimension-cap successes, 12 dimension-cap refusals, 26 AD refusals, six real allocation failures and six recoveries in the same children.

The finite backward gate completed 1,174 backwards, 2,026 transaction rollbacks, 12,362 frames and 17,428 full tensor images; all 284 cases reclaimed their objects. It uses frozen original expectations rather than a fresh Torch process.

Expand completed 22,498 frames and 21,951 full Owner observations. During that execution, lossless 64 KiB content-addressed storage retained every observed byte: 102,845,845,872 cumulative logical bytes, 16,274 unique Owners and 44,455 unique blocks. Its compressed block payload occupied 55,105,420 bytes, excluding manifests and other records. The separate readback gate reconstructed every complete Owner observation and checked its length and SHA-256. No Owner sampling is used.

The actual reference is CPU PyTorch 2.15.0+cpu, source commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 dispatch. The official wheel SHA-256 is `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`. Expand and unfold reference collection verify all 12,567 immutable installed members before and after execution. The local reference environment shares system support dependencies; the aggregate result therefore records `private_reference_dependencies_verified: false`. The fresh Add/view-chain comparison does not claim replay of the original complete private-interpreter custody.

[local-integration.json](local-integration.json) binds the complete gate records and final image. [local-results.json](local-results.json) records build modes, exact report identities and scoped counts. The executor subsequently reset and cleared its temporary filesystem. The committed result summaries, whole-report identities and source survived; the raw local observations from that execution are no longer available. The CI independently regenerates and uploads its own complete source, process streams, references, native observations and partial failures. The native application has since been cold-built again to the identical 7e9d7b59 executable; that rebuild does not recreate the lost numerical observations.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/unified_autograd_v1/build.py \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/generator-session-linker32 \
  --output /absolute/new/unified-native
```

By default, the builder reconstructs the complete 2,019-function parent and all unchanged original 2,077 source constructors. It fetches only the fixed historical transpose source through an isolated Git store. `--original1572` supplies that exact source directly. `--source2019` and `--source2077` accept only exact complete source identities and explicitly report skipped source construction. Every native object is compiled anew.

The preceding local build reconstructed both parent sources from constructors. The final corrected local build supplied their exact fixed aggregate sources, reconstructed later compositions and cold-compiled all 40 objects. Those are separate, explicitly recorded observations. Neither mode substitutes a historical native object.

The numerical commands are maintained in [hia-autograd.yml](../../.github/workflows/hia-autograd.yml). It bootstraps the compiler and linker from pinned HIA source, performs the default full source reconstruction, installs a complete hash-locked private reference environment, collects fresh actual Torch observations and executes all populations above on one ELF. Its final verifier requires both private dependency observations and the complete layout Owner readback.

For an already completed local bundle:

```sh
python3 -I -S -B tests/unified_autograd_v1/verify.py \
  --application /absolute/unified-native \
  --evidence /absolute/complete-evidence \
  --wheel-reference-only \
  --output /absolute/new/local-integration.json
```

Omit `--wheel-reference-only` only when the bundle contains the complete private-dependency and actual-import records required by the default verifier.

## Remaining scope

An Owner selects one typed autograd family for mutating AD work; cross-family graphs remain outside this integration. Layout domain limits and separate AD refusals retain their original status. The complete original training corpus on this new image, wider devices, frontend compatibility and full PyTorch declaration, derivative and subsystem qualification remain independent work.

The earlier [build-and-unfold.json](build-and-unfold.json) records the prior uncorrected `921fb218...` image and its actual unfold result. It is retained as history and does not supply acceptance of the final image. The first hosted autograd run [49506512141](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49506512141) succeeded for its earlier 2,071-function build and branching gate; acceptance of the new full workflow requires its own completed run. Full PyTorch rewrite completion remains false.
