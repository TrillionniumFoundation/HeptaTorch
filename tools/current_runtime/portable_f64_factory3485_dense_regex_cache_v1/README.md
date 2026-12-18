# Fixed dense-parser regex-result cache: source-only prototype

This independent package makes three explicit substitutions in the complete fixed dense parser. It is not connected to the existing eight-file or 48-file readers. A successful source or finite-control result does not qualify a complete reader, a pair, a profile, compilation, native execution, or Torch numerical behavior.

## Original and exact source change

The original is 18,770 bytes, SHA256 `46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71`, Git blob `5ba3bcf4e35a9aa2a2613dec4ebaa0f0ff0a59d0`. Its fixed provenance is commit `3a4cd0227153460c476315886d9a419b22060934`, path `tools/current_runtime/f64_factory3485_argument_guard_v1/basis-dense-parser.py`. The complete original is included.

Only these collections inside `parse_source` change:

1. The block-header `re.findall` results for a complete function body.
2. The fixed `CALL.findall` target results for that same complete body.
3. The final whole-source block census `re.findall` results.

Each replacement occupies one physical line. The whole file has an exact forward transform and inverse, and every other complete function remains byte-identical. The original signature, every `require` expression/message and order, all limits, source lines, function locations, complete result construction, and return statements remain. Loading derived bytes uses the original absolute logical filename and an explicit non-main module name. Executed derived bytes and their complete inverse are reported; they are not represented as execution of the unchanged original body.

## Cache boundary

Each key includes a fixed expression identity and the entire immutable input bytes. Values are tuples of immutable bytes in the original regex order. Every collection call receives a fresh list; the original parser then builds a fresh complete result graph. No definitions, signatures, imports, exports, calls dictionary, gate result, file read, input identity, or input hash is cached.

Retention is bounded by 64 MiB of charged input-and-result byte payload, 16,384 entries, and 131,072 result records. These are retained-data limits, not a process RSS limit. Dictionary, tuple, integer and bytes-object overhead remains additional. LRU eviction, a disabled cache, oversized payloads, and non-exact-bytes inputs cause complete scans; they do not truncate source or change admission limits. Scanner errors propagate and are never retained.

The admitted equivalence domain is the fixed single-threaded parser with unchanged `NAME`, `CALL`, and `re` globals and ordinary value/order observations. There is no claim for arbitrary scanner replacement, monkeypatching, concurrent calls, bytes object identity, or resource-exhaustion timing. Additional helper frames on a scanner/helper exception are outside the ordinary original-guard whole-trace claim.

Any future integration must preserve every original physical read, hash, file identity check, loading order and original compile filename. This prototype performs no such integration.

## Reproducible source-only commands

Use the exact CPython 3.12.16 executable with assertions active and `-I -S -B`. Obtain the complete SHA256 of the included `inputs.json` from the published lock or immutable evidence:

```text
python3.12 -I -S -B source.py --expected-inputs-sha256 LOCK --output FRESH_SOURCE_OUTPUT
python3.12 -I -S -B controls.py --expected-inputs-sha256 LOCK --output FRESH_CONTROL_OUTPUT
```

The source CLI derives the complete candidate and inverse without calling `parse_source`. The finite controls call the original and derived `parse_source` on 563 synthetic source envelopes, including unchanged boundaries for parameters, results, blocks per function, functions, total blocks, instructions and source bytes. They compare complete typed values, dictionary order, the entire original `require` decision sequence, and complete uninstrumented original rejection tracebacks on misses and hits.

Controls also check graph/list mutation isolation, three distinct regex identities, mutable/non-buffer behavior, all three capacity dimensions, actual eviction, uncached partial scanner errors, whole-source/API rejection, and real multiline/filename trace counterexamples. Synthetic envelopes are not native-validity fixtures: the original parser itself states that native tools check HIA semantics.

The reports record actual accepted/rejected populations and complete evidence. A cProfile cumulative-time attribution is not a savings estimate. This package has no performance qualification.
