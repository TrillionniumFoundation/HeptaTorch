# Memory-format frontend and native gradient-layout events

This increment is qualified against the frozen populations listed below. It does not close the full PyTorch rewrite or the 17 global HOLD gates.

## Exact source chain

The warning application consumes the F32 no-grad-fill source root whose runtime is
617b4c0a56c7cbd1df62012cfc18db1329f0eaf59db3115bfd8b2b730ffbeb4a and manifest is
8e8a08d344621728c24bdbe23307f229f1e1e2efcf17e1604ba101b25e71b6e4.
It produces runtime 04ec01b52323a926099945184e20ecd4f8d20455b006c83996b9ed1aabdaef57
and manifest 35746baa1598ffb148da3daecb8f04d9d8311ea1979a2593af0fa937874819ef.

Run each source phase into a fresh directory:

    python3 -I -S -B FILL_PACKAGE/apply.py --basis GRAD_SOURCE --output FILL_SOURCE
    python3 -I -S -B WARNING_PACKAGE/apply.py --basis FILL_SOURCE --output WARNING_SOURCE

The fill package is f32_nograd_fill_r39_v1; its exact predecessor is c150/8301.
WARNING_SOURCE contains tools/current_runtime/source directly. A caller can then
invoke the unchanged cold builder once for the final 34 units, without compiling
any intermediate source phase. The warning generator also has an explicit
--basis, --candidate, --carriers, --output interface; its fixed template creates
the same contract and application bytes.

The warning phase changes nine existing complete functions, adds five, and moves
three unchanged complete functions. All 3,870 other prior core bodies are
identical. Seven unit files change; the two support units retain their complete
bytes, including private functions. The complete 38-file predecessor is recovered
under inverse/basis. Original 14 capacities remain unchanged. There are 3,884
core functions, 39,813 blocks, 178,262 instructions, 3,895 global exports and
32,711 source external calls (57 below the unchanged 32,768 limit).

## Runtime behavior

The existing native layout predicate is checked only after successful additions
to an already defined leaf gradient. The first gradient definition and retained
nonleaf outputs do not produce events. The snapshot contains both actual shapes
and strides, supports ranks through four, and owns no Tensor reference. Opcode
60133 validates all seven reserved operands and returns either no payload or
144 bytes. Repeated queries do not consume the snapshot. A committed 57/58
backward replaces the prior snapshot; atomic refusals roll back the trial state
and preserve the old snapshot. The Python layer reads the diagnostic under the
same session lock as backward and implements process-wide default once behavior.

The memory-format frontend dispatches existing native commands 143/144/145.
A matching contiguous query returns the same Python object without acquiring a
second public reference. Tensor values and gradients remain native. The separate
owned-gradient correction balances cached getter references without changing the
global wrapper or publisher. The final source retains the F32 no-grad fill
admission and shared version/Saved behavior.

## Finite observations

- Frozen memory-format population: 1,020 contiguous cases, 1,020 clone cases and
  40 argument/identity controls. The 1,020-per-operation set is the selected
  real/bool subset of the earlier 1,428 population, not a claim over omitted
  complex or higher-rank contracts. 2,080/2,080 pass, with all 350,235 semantic fields
  compared. No field, warning, signed zero or NaN representation was normalized.
- Original 141,378 saved request/response frames replay exactly. Complete replay
  observations are byte-identical. All 2,080 native sessions terminate cleanly;
  released public Tensor handles are revoked and the native audits pass.
- Independent warning population: 16 cases, 19 groups, 2,339 fields; all pass.
  It covers first/second/third accumulation, getters, clone versus mul, layouts,
  empty/scalar cases and once behavior across sessions in the same process.
- Original Saved/fill population on the final combined candidate: 34/34 pass,
  6,182 fields, 3,014 exact replay frames. It covers the backward-error path
  touched by the frontend diagnostic query.
- Native protocol controls: 14/14 pass, including all reserved operands,
  repeated snapshots, snapshots after source objects are released, normal and
  partial backward, atomic rollback, and 5,957 successful event responses versus
  5,958 responses rejected with capacity status 3.
- Two independent cold builds produce identical complete image, runtime,
  manifest, link request and 34 object files. The image is 14,589,952 bytes with
  SHA256 a8cf3b0b3f04780b8864dd569c17c3e5c71c95d18463bd17e98626d8c6daea9d.
  Maximum stack path is 392,608 bytes; required stack including reserve is
  396,704 bytes. build.json includes per-build paths and is separately pinned.

The warning reference is the actual installed PyTorch 2.15.0+cpu build with git
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, not the separately audited source pin
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Complete installation-tree observations
are retained, but missing historical installation provenance is not inferred.
production_oracle_qualified remains false. Higher-rank warning snapshots,
warnAlways overrides and all warning-error filter configurations are not
qualified by these finite populations.

All earlier candidate failures, source-placement attempts, frozen expectations,
complete SDK returns and full binary traces remain preserved. Small public
receipts and source carriers are indexed separately from the private bulk trace.
