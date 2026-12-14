# Construct the complete float1660 source once per dependency node

This source-only launcher removes repeated ancestor reconstruction from the
fixed 1,660-function build. It executes **35 complete original production
constructors**, supplies explicit complete parent source files, and retains
every original source-admission report.

```sh
python3.12 -I -S -B tools/current_runtime/rankn_source_pipeline_v1/build.py \
  --output /absolute/path/to/new-source-directory
```

The output directory must be new. The final file is
`<output>/aggregate.hepta`:

- 1,660 functions.
- 5,255,630 bytes.
- SHA-256 `6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904`.

Each layer is retained as
`layers/<original-module>/aggregate.hepta` and
`layers/<original-module>/source-admission.json`. The top-level `build.json`
records the actual constructor executions, dependency memoization events,
original receipt identities, all fixed output identities, and elapsed time.

## Why a dependency launcher is necessary

Several older constructors unconditionally reconstruct their parent even when
a complete parent file is supplied. The integer kernel integration also asks
three component constructors to independently reconstruct the same parent.
The float arithmetic and reduced-float integrations branch again. Recursively
starting the final constructor therefore repeats the same fixed source work.

The full default recursive constructor was executed separately and produced
the same final source. The new launcher's first complete passing run took
27.26 seconds in the recorded environment. Its result was compared with that
default output using complete byte equality. This measured time is evidence
for that run, not a fixed CI deadline.

## Exact dependency handling

The launcher does not edit any original composer, derivation, profile or HIA
file. Its manifest fixes 507 complete repository input files and every layer's
source hash, byte extent and function count.

The original `compose` function for each of the 35 production nodes executes
once, with its original validation predicates. Its explicit parent arguments
refer only to fixed tracked source or earlier files constructed during this
invocation. The 1,317-function root is the tracked complete HIA file
`tools/current_runtime/integrated_is_set_to1317_v1/aggregate.hepta`, fixed at
SHA-256 `f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79`.

An isolated loader handles the original constructors' remaining implicit
ancestor calls. For a previously completed production node, it reads back the
complete source and the exact original report written during this invocation.
It checks both complete hashes, checks any supplied parent arguments, and
returns a separate copy of that original report. It rejects a request for a
node that has not yet been constructed. It never imports an older generated
source or a receipt from another build directory.

This loader supports both original module-loading styles: importlib file
loading and explicit compilation into a module namespace. It executes the
complete fixed Python source and changes the dependency lookup for completed
constructor nodes. Original tensor assembly and source-validation bodies are
unchanged. The passing run made 28 such dependency reads; these are explicitly
recorded as memoization, not additional constructor executions.

Each source and original report is written and read back in a fresh layer
directory. The launcher checks every repository input before and after the
build, rechecks every generated source and report, and binds the actual launcher
and manifest bytes.

## Output and scope

The final source is suitable for:

```sh
python3.12 -I -S -B tools/current_runtime/rankn_combined_v1/build.py \
  --float-source /absolute/path/to/new-source-directory/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker32 \
  --output /absolute/path/to/new-combined-build
```

The pipeline starts no native compiler, linker, historical executable, or
Torch process. It does not accept a prior native build receipt in place of
source reconstruction. Its source and dependency checks do not transfer
runtime qualification from any earlier image. The report keeps
`runtime_qualified` and `full_pytorch_rewrite_complete` false.

