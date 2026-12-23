# Complex fill capacity: complete HIA source and native reproduction

This increment removes the obsolete 256-element refusal from the HIA function
`complex_fill_v1`. The existing dynamic address preflight already validates every
element before any write. Dtype admission, no-autograd admission, geometry and Storage
bounds, shared Version identity, and one committed version increment remain enforced.
The existing global complex geometry limit of 16,777,216 elements is unchanged.

## Source change

The parent is `complex_rankn_alias64_r40_v1` published at
`684d13acae3d46b54c1b9a460428982a09aa6265`.
`restore.py` first reconstructs all 59 parent files through its pinned public
entry, then applies one complete function replacement to the aggregate and its owner
unit. It verifies both complete inverses, every unchanged function and source file,
all 59 target hashes, the original 14 toolchain limits, and exact unit ABI.
There are 3,941 functions, 42 compilation units and 32,687 external calls.

## Reproduce

Use an absolute repository path and an absent output path. The compiler and linker
must match the exact executable hashes listed in `INPUTS.json`.
The input-index hash is recorded in `QUALIFICATION.json`.

```text
python3 -I -S -B tools/current_runtime/complex_fill_capacity72_r40_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/new-fill72-output \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --inputs-sha256 <published-input-index-sha256>
```

The entry reconstructs the complete source, executes 42 native compilations and one
link, checks all 42 exact object files and the exact native image, runs the original
72-case fixture, replays its complete saved communication, and compares all 14,832
semantic fields with frozen observations produced by actual PyTorch. Fresh, replayed
and archived native observation files must be byte-identical.

The frozen fixture is complex64 and complex128 × ranks 1, 4, 5 and 64 × element
counts 256, 257 and 1,025 × leaf, nonzero-offset stride-2 alias and overlapping
stride-0 alias. Each case checks full before/after bytes, shape, strides, offset,
shared Storage and Version, exactly one version increment, returned object identity,
audit, and final release. No expected output is computed by the fixture generator.
The actual reference uses PyTorch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.

## Preserved evidence and scope

`restore_evidence.py` verifies and restores every archived byte. The archive
includes the original 24-pass/48-refusal capacity baseline, all 72 actual-PyTorch
records, all 72 corrected native records and their wire replays, source construction,
cold compiler/linker inputs and outputs, durable process receipts, and the complete
same-image original 2,130 numerical plus 14 protocol regressions. The original suite
passed 358,756 fields with 2,134 native sessions and 2,114 saved-frame replays.

The public entry executes HIA and uses the archived actual-PyTorch reference.
It does not execute PyTorch or rerun the original 2,130 suite. Those earlier executions
are kept in full and their exact image identity is checked. The 72 cases qualify the
listed capacity and layout combinations; they are not exhaustive enumeration of the
entire admitted range. Default-runtime promotion, complex autograd, and the remaining
full PyTorch compatibility gates are separate work.
