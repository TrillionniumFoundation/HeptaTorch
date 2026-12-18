# Read-only attribution of the preserved 6178 profile

This package analyzes the existing complete cProfile result from commit `a7ae8185034999a09e63e718ed25777ff44889a9`. It does not run the binding reader, a new profiler, HIA, a compiler, Torch, or any native or numerical test. The original single-bind result and the failed pair remain unchanged.

The original 14,527,428-byte call table has SHA256 `400bd4f7fe6714e2688bea642eedcf5c61f522417fb6bb4c5eabf3aae6f9f0ab`. Its 57-member preservation ZIP was fully recovered and checked. `readback.json` records that new local copy; its local inode does not replace the original execution identity.

The analysis retains all 5,264 original code-object entries in its source input. The report keeps the complete selected parser entries, all 64 incoming edges to the pattern `findall` primitive, and all 185 incoming edges to Python `re.findall`. Those edges sum to the corresponding original call counts and cumulative times. Grouped summaries retain every contributing index, code-object identity, filename and bytecode hash. Grouping is descriptive, not proof that different modules have equivalent globals or source.

| Function group | Calls | Self seconds | Cumulative seconds | Scope of the observation |
| --- | ---: | ---: | ---: | --- |
| `join3470.functions` | 17,682 | 21.791834642 | 31.522556717 | Three original code objects; the original function-census regex still accounts for 9.639181793 seconds |
| Dense `parse_source` | 1,083 | 5.993404247 | 57.481513087 | Forty-five original code objects; regex wrapper edges total 24.102953340 seconds, direct call-target regex edges another 2.404043473 seconds |
| Original `check_function` | 79,881 | 6.729197008 | 28.997383375 | Includes its own parser and validation work; cumulative values overlap child costs |
| Factory `functions` | 77 | 14.971917711 | 15.450711441 | Uses complete match offsets and exact source reconstruction |
| Entry `functions` | 52 | 9.945385871 | 10.259811482 | Also enforces the exact 3,485-function population |
| Guard `funcs` | 42 | 7.708107025 | 7.743479213 | Two code objects; includes normal and rejection-control use |

These totals are not predicted savings. There are no per-call raw arguments or cache-hit observations in the original table. Python `re.findall` cumulative time includes the regex primitive and compilation lookup, so it must not be added to the primitive's 51.610744775 seconds.

The source review identifies narrower possible changes, without implementing them. Dense `parse_source` returns fresh nested dictionaries, mutable sets and a list; sharing its whole return object would need a separate proof. Caching only its three fixed regex collection expressions could preserve each original validation, provided exact input bytes, pattern, flags, fresh collections and trace behavior are accounted for. Factory and entry parsing require `Match.start()` and `Match.end()` as well as both captured byte strings; the current two-group cache cannot be substituted directly. Every source read in this analysis is pinned and reread unchanged.

`attribution-v1.json.gz` is the complete 4,756,745-byte report, uncompressed SHA256 `91a4af361b60336a2187f578235715d2d57bf5bfe95adc45b75c7f28bfe22610`. Compression was independently decoded through complete CRC/EOF and compared byte for byte. The analysis script only reads preserved JSON and Python text using `ast`; it never imports or executes the original producers. The tool observation preserves the actual successful local read-only analysis.

No optimized binding, pair, source gate, native gate, or 1,200-second budget is qualified by this package.
