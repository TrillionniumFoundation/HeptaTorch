# Common cumulative scan autograd source

This candidate composes the exact 3,845-function storage-growth source with 18 private F32/F64 scan derivative functions and 67 common graph function bodies. Thirteen original public bodies are replaced; the other 3,832 original function bodies remain byte-identical. Thirty-five derived bodies have complete forward and inverse substitutions. The complete parent source is recovered byte-for-byte by the recorded inverse. The resulting source has 3,917 functions and SHA-256 `8240cb349313e990b0cc4cf8754af2100a8e6e7a26b8b7bbbb7e2ba2abd46758`.

The original parser, block-arity checker, SSA-slot checker, signature checks and complete runtime call graph checks passed in job `1a29024a61f-774e-9c38`. Maximum SSA slot among changed or added bodies is 631 under the unchanged 2,047 limit. This publication records source validation only; native compilation and the frozen 480-case behavioral comparison are separate qualification steps. No full-PyTorch compatibility gate is closed by this source report.

The common implementation adds public cumulative sum/product construction, Saved input/output version preflight, backward propagation through scan chains, logical-stride gradient copying, leaf gradient accumulation, retained-gradient bindings, public gradient query and graph-row release. The fixed reference remains 240 geometries for each of the two operations, including scalar, empty, strided leaf views and mutation cases.

`functions.json` and `derivation.json` are complete generator inputs; `functions.hepta` is their ordered HIA source view. `derive.py` reads pinned original source and checker files, writes into a fresh output directory and fails on mismatches. It never treats a historical native result as qualification of this candidate.
