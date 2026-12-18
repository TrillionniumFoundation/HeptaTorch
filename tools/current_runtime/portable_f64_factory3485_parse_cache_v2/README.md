# Fixed parser cache with original filenames and source lines

This independent v2 package derives the published v1 producer from commit `c3f8e02edb42011cece848fe7ec13383060cf8fe` by three explicit, complete literal spans. The two generated match-collection expressions each remain one physical line. The loader compiles the declared derived source with the caller's original absolute logical filename.

The eight original v1 files remain complete under `basis-v1/`. The runtime candidate is under `core/`. Its cache, original source bootstrap, original 702-case controls, documentation, and both complete parser bases are byte-for-byte unchanged. Only `core/derive.py` changes, and its complete identity is propagated into `core/inputs.json`. The outer package lock binds all nineteen source and documentation inputs.

## Exact source contract

`prepare.derive_v2(original_producer_bytes)` returns the complete v2 producer and its three-span inverse proof. Every original producer function except the loader is identical; the loader changes only its compile filename expression. The two other edits are module-level byte literals for the generated parser bodies. `prepare.inverse_v2(candidate, original)` restores the entire published v1 producer.

The original `derive.derive(original_bytes, role)`, `derive.inverse(candidate, original, role)`, and `derive.load_derived(original_bytes, logical_path, role, cache, name)` interfaces remain available in `core/derive.py`. Each parser still differs from its fixed original by exactly one match collection expression. The original comprehension, full function values, insertion order, every population/count guard, and return remain active on misses and hits. The source preparation checks whole-file newline counts and every complete function's first and last physical lines.

The caller must retain its original complete file reads, hashes, mode checks, physical identity checks, and loader read order. This helper does not implement or replace those reads. Using the original logical filename is an explicit compatibility choice for the derived body; the executed source hash and complete inverse must still be reported. It does not claim that the original parser body executed unchanged.

## Finite control commands

Use exact CPython 3.12.16 with `-I -S -B` and fresh output paths:

```text
python3.12 -I -S -B prepare.py --expected-inputs-sha256 OUTER_LOCK --output FRESH_PREPARATION
python3.12 -I -S -B core/source.py --expected-inputs-sha256 CORE_LOCK --output FRESH_SOURCES
python3.12 -I -S -B core/controls.py --expected-inputs-sha256 CORE_LOCK --output FRESH_CONTROLS
python3.12 -I -S -B trace_controls.py --expected-inputs-sha256 OUTER_LOCK --controls-report FRESH_CONTROLS/report.json --expected-controls-sha256 WHOLE_REPORT --output FRESH_TRACES
```

The unchanged controls retain all 702 differential cases: 560 accepted and 142 rejected, plus all 22 container/capacity controls, 17 source/API rejections, and two partial scanner failures. The additional trace command binds that complete actual report and compares the full `traceback.format_exc()` string for every one of its 142 exact-byte rejecting cases, on an actual miss and an equal-bytes hit at the same callsite and logical path. Two accepted cases check the capture harness. Eight further controls include real counterexamples for retaining only the filename or only the line count.

## Claim boundaries

The full traceback claim covers the 142 original exact-byte rejection fixtures and their retained guard failures. Non-buffer scanner exceptions, resource exceptions within helper allocation or hashing, arbitrary globals monkeypatching, reflection, concurrent calls, and bytes-object identity are outside that traceback claim. The unchanged finite controls continue to compare non-buffer exception types and messages without claiming their full call stacks.

The cache remains bounded by charged payload bytes, entries, and retained records; these limits are not a process RSS guarantee. No original process budget changes. These source and finite controls execute no complete binding, current aggregate source gate, cold build, native program, pair, profile, or Torch computation, and establish no performance or numerical qualification. Published v1 evidence and the running reader remain separate.
