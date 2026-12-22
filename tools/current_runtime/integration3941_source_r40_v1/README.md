# Integrated 3941-function source

This packet reconstructs the exact integration whose first native cold build is recorded here. It combines 27 complete function replacements and six added functions with a fixed 3935-function source basis. All 3908 unselected bodies remain byte-identical. The target contains 3941 core functions and 28 support-local functions, placed in 41 units. Both support units are copied unchanged.

## Reconstruct the source

Supply a complete repository-shaped 3935-function basis. Its runtime must be 12938614 bytes with SHA-256 `60b7dfe2d6912605bc64a903cdcb71511c491f06c868869d29b1cafe329012a2`; its manifest must be 8900 bytes with SHA-256 `513cc4d321c352710b43d12a30e4c6b0b39868fea934db7a4302679850961d86`.

```sh
python3 -I -S -B tools/current_runtime/integration3941_source_r40_v1/apply.py \
  --basis /absolute/path/to/3935-repository \
  --output /absolute/path/to/new-integration-output \
  --inputs-sha256 4fc4ed5ba5af2170ca6dcc980a74553aa51edc3c6afed1e3a39c025e250bae18
```

The output must not exist. The entry rejects optimized Python before creating output, binds every executable resource by complete SHA-256, and validates every original source unit. It emits the candidate under `OUTPUT/candidate`, saves all 40 original units plus their runtime and manifest under `OUTPUT/inverse/source`, and writes a complete source replay report to `OUTPUT/report.json`. The supplied 13 Python modules are an explicit frozen client snapshot; the entry does not patch the caller's installed Python package.

The exact output runtime is 12980377 bytes / `44be433ca2c0144d587cfc176c8094c39a135189cf358e15e91fe1c7ff010d29`. The exact output manifest is 9147 bytes / `b8e4bb05275bdd487c2320a9ab5f8cb25c8292da75b4ac2871a5e058b155efda`. Every emitted unit must match that manifest byte-for-byte. The entry also validates the module DAG, the complete scoped function DAG (3969 nodes and 21375 distinct edges), the aggregate inverse, original unused imports, all 13 client modules, and unchanged input/output bytes and nine physical fields. Copy identities are recorded as new identities.

## Observed native build

`reports/source-layout.json` records the accepted full-function placement. `reports/cold-v1.json` records the actual first cold build: 41 compiler objects, 42 compiler/linker processes with terminal exit zero and complete streams, 45 whole products, and actual ELF external relocations equal to 32768. All 14 original tool limits remain fixed. This build has zero relocation headroom.

The resulting native image is 14905344 bytes / `590f3db7d45015af249d6e2e56e1fb508cc7afa85065a2ac3601ae00fee558a4`. No object files were reused. The cold controller binds the source closure and fixed compiler/linker tools, verifies exact link-request bytes, and checks all accepted input/output bytes and physical fields. A source-only reconstruction does not execute the compiler and does not transfer numerical qualification.

`SOURCE_DELTA.json` contains every complete before/after body; `UNIT_LAYOUT.json` contains exact ordered definitions and imports. `EXECUTIONS.json` retains the original four rejected layout searches and the successful fifth search, including their complete streams, as well as the actual cold terminal evidence. SSH transport errors and raw SDK envelopes are retained separately in the operator's private custody records.

## Scope

This integration includes the F64 retained-view history layer, dtype-audit connection, native version-query routing, metadata integration, and F32 no-grad leaf admission. Its source and cold-build observations are finite. Separate numerical suites keep their original fixtures, comparisons, failures, and candidate bindings. The subsequent grad_fn query and further metadata changes are separate candidates. All 17 full-rewrite gates remain HOLD; this packet does not assert a complete PyTorch rewrite or change default bindings.
