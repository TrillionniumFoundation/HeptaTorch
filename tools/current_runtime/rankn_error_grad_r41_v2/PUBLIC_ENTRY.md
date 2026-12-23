# V25r2 public reproduction

The actual complete Make invocation passes all 39 supervised phases in a fresh directory. Its [report](evidence/complete-entry.json), [terminal record](evidence/complete-entry-make-terminal.json), [stdout](evidence/complete-entry-make-stdout.bin) and both [input/cold-build](evidence/complete-entry-postcheck.json) and [historical-raw](evidence/complete-entry-legacy-postcheck.json) postchecks are included.

## Run

From the repository root, with Python 3.12:

```sh
make native-error-grad-v2-reproduce
python3 build/rankn-error-grad-r41-v2/python.py build/rankn-error-grad-r41-v2/example.py
```

The output directory must be absent. Select another location with `HT_ERROR_GRAD_V2_OUTPUT=/absolute/fresh/path`; select the interpreter with `HT_ERROR_GRAD_V2_PYTHON=/absolute/python3.12`. The default timeout is 1,800 seconds and child supervision uses the native supervisor.

The entry restores the exact compiler and linker from published repository inputs. An explicitly supplied pair uses `HT_ERROR_GRAD_V2_COMPILER` and `HT_ERROR_GRAD_V2_LINKER`; both must match the accepted identities. This skips the tool-restoration phase, giving 38 phases. The published 39-phase qualification uses default restoration and the formal repository Make recipe.

## What the entry verifies

The source chain retains all V24 stages and adds V25r2 forward/reverse application. Each of its seven later source stages compares all 46 source files in both directions. Every original seed, view, computed, leaf and error resource closure is checked before cold compilation, including the frozen indices.

The entry builds 42 modules and links the fixed 3,965-function image. It then runs every prior F64, complex184, seed, leaf, historical2130/protocol14, paired example and launcher population, plus the frozen error16 population. The new gate requires sixteen cases, 32 error events, sixteen lifetimes and sixteen saved-wire replays; actual Torch references were collected independently and reproduction consumes those frozen observations.

Product identity and function-count bindings are explicit. [ENTRY_BINDING.json](ENTRY_BINDING.json) reverses all 36 literal edits into the complete original V24 entry. [METADATA_BINDINGS.json](METADATA_BINDINGS.json) preserves complete original seed/view/computed qualifier byte inverses. The original leaf16 qualifier runs unchanged, and the complex qualifier's product/count bindings also preserve its whole original inverse. The paired thirteen-module client is unchanged.

The original six-case seed-domain observer retains four passes and two preserved failures; a separate positive transition verifies both geometries against actual Torch. Every original numerical value, tolerance, lifecycle predicate and saved-wire comparison remains intact.

The [qualification](QUALIFICATION.json) gives exact products, population counts, accepted-input identities, archive boundaries and integration status. The complete per-case raw directory is retained separately on the execution host.
