# Logical/tracked canonical HELD SOURCE workflow

This is a separate SOURCE-only execution wrapper for the reviewed canonical candidate. The original canonical core, common programs, f58 collectors, and existing native workflows remain unchanged. The source gate cannot admit a native Runtime or count numerical comparisons as executed.

## Exact input and process contract

The wrapper preserves all 854 canonical input pins in their original order, including 322 complete Python programs and all 23 original binary fixtures (131,192 bytes). It adds four inputs: the complete canonical fixture, the reviewed execution contract, the new post-process gate, and the new emitter wrapper. This gives 858 pinned wrapper inputs and 860 sparse checkout paths after including the wrapper input and workflow. The checked tree d44a133d96bc81868b91bb026bdfb94ef0238302 at commit 64f2b57721ed82714ddcaa840dcd41866fbc8c08 already contains 856 of those paths; only the four wrapper execution files are new.

The source child runs CPython 3.12 on Linux x86_64 with `-I -B -S`, from the exact checkout root, for at most 600 seconds with a 30-second TERM-to-KILL grace. Its output is the fresh directory specified by the reviewed execution contract. Complete stdout and stderr are captured in two adjacent fresh files while the child runs, then moved into the output directory after it stops. Its exact exit status is retained and returned by the workflow step.

The original 34 HELD entry, binding, and empty-file controls remain unchanged. The independent post-process gate reads the entire original report, validates its exact fixture and schema, re-reads all 854 inputs and their physical custody, checks the 216 declarations / 215 names / 214 unchanged declarations and both full `Tensor.grad` accessors, and validates the historical 11 raw report parts and original finite-plan counts recorded by the complete verifier. It also executes nine distinct report/exit rejection controls. This is a separate post-process count; it does not replace or rename the original 34 SOURCE controls. The gate has a separate 120-second limit with 30 seconds of termination grace.

## Complete evidence and bounded console

The fixed original framed emitter remains d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433. Its 2 MiB budget, complete index reservation, complete-file framing, and refusal to emit partial JSON are unchanged. The wrapper emits eight stopped SOURCE roles. It preserves the complete emitter stdout in the artifact and prints that whole file only when it is within the same 2 MiB budget. An INDEX record never substitutes for the original report.

One artifact retains the entire output directory, including hidden files, all original reports, all source/gate/emitter stdout and stderr, all exit receipts, and the console index. It uses the unchanged fixed upload action with compression level zero and an error for a missing directory. All post-process and artifact steps run with `always()`; any source, gate, or emitter failure returns nonzero. The successful expected ZIP member names are listed in the closure, with the fixed action layout proof. No artifact or log was fetched while authoring this wrapper.

## Review and activation boundary

Complete workflow, gate, emitter, and input derivations replay both forward and backward. The core READY is f022b91ed2c3e9d9b7ca2c33373c0d8316b1b0ef; its getter/setter repair is preserved. The wrapper's 95 hosted checks cover source bindings, complete input order, checkout paths, command context, deadline and output retention rules, and the full derivations. Actual CPython execution is still required. The three original binary bodies that the connector could not represent are not guessed; the actual checkout must verify all 23 original byte sequences before SOURCE can pass.

The branch owner publishes the new immutable files and workflow to trigger this SOURCE run. This wrapper requires only `contents: read`, uses the exact event commit, keeps credentials out of the checkout, and introduces no native activation. A successful HELD report remains distinct from the future canonical-admission SOURCE report required by f58: the full 322 method controls, actual 26+4 staging/import checks, `source.whole(Path, pin)` interface, two cold builds, and 1680/840 finite comparisons remain separate required gates.
