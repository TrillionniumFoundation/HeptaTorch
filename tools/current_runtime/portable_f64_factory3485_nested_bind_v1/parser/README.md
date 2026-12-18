# Fixed pure parser match cache candidate

This package derives two complete Python source files with one explicit expression change in each: the match collection in the original `basis-join3470.functions` and in `guard_relations.funcs`. The original dictionary comprehension, complete body values, insertion order, population/count checks, rejection messages, and return statements remain in their original functions and execute on every call, including cache hits.

## Scope and API

`derive.derive(original_bytes, role)` accepts only the entire fixed original source for role `join3470` or `guard_relations`. It returns the complete derived source and a complete reversible source proof. `derive.inverse(candidate, original, role)` restores every original byte. `derive.load_derived(original_bytes, logical_path, role, cache, module_name)` loads the declared derived body with the original logical module path. Its caller must preserve all original whole-file reads, hashes, mode checks and physical identity checks. It does not perform or replace those checks.

`cache.MatchCache()` retains only immutable pairs of whole-match and name bytes. Each key contains the complete fixed parser tag and the entire immutable input bytes, not a content digest alone. Each call receives a fresh match list; the retained original comprehension then returns a fresh dictionary. Changing or clearing an earlier dictionary or returned match list cannot change retained cache data. The original source bytes and text outside function bodies remain separate; function values must never be concatenated as a substitute for the original source.

Default retention limits are 64 MiB of charged raw/match/name payload, 8 entries and 32,768 records. Entry and record limits also bound the number of retained Python containers. These are retained-data limits, not a claim that whole-process RSS is bounded by 64 MiB. Oversized inputs and capacity eviction affect retention only. Mutable and non-exact-bytes inputs always scan again. A failed scanner is never cached. All original process time, memory, CPU, input and numerical budgets remain external and unchanged.

This is a candidate for the two fixed, single-threaded generated call sites with unchanged regex globals. It is not a generic memoizer for arbitrary callbacks. The guarantee concerns normal output values, insertion order and original guard decisions. It does not claim equal bytes-object identity across calls, reflective equivalence, behavior under monkeypatching, concurrent access, or identical timing of resource exceptions.

## Source-only commands

Use the actual SHA256 of this package's complete `inputs.json`:

```text
python3.12 -I -S -B source.py --expected-inputs-sha256 WHOLE_LOCK --output FRESH_SOURCE_OUTPUT
python3.12 -I -S -B controls.py --expected-inputs-sha256 WHOLE_LOCK --output FRESH_CONTROL_OUTPUT
```

Both entry points require exact CPython 3.12.16 and active assertions. The source command only derives source and checks complete inverses. The controls execute the two complete original and derived pure parser functions on finite fixtures. They compare complete values/order, exception type/message, and every original `need` event on both misses and hits. Cases distinguish the two regex contracts and include count failures, duplicate functions, incomplete functions, mutable inputs, all 256 single body bytes, return-container isolation, capacity bypass, eviction and source mutations.

These controls do not execute any full binding, original source reader, current aggregate source gate, compiler, native program or Torch computation. They create no performance, cold, pair, profile or numerical qualification. The existing cold and source inputs are not modified.
