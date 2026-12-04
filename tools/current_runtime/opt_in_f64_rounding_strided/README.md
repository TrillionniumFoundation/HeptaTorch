# F64 strided trunc, floor, ceil and frac

This native extension adds valid strided and offset F64 inputs for command 3 operations 19, 20, 21 and 22. Only opt_in_round_f64 changes. Every numerical word kernel and 11 pinned dependencies remain byte-identical; operation 26 abs retains its previous geometry and output allocation path. F64 gradients retain the actual constructor refusal.

## Required execution

The original unchanged qualifier requires 640 strided/layout cases, 2,380 original dense cases, 320 parent/candidate abs boundary observations, 26 controls and 4 actual OOM/recovery processes. It compares fresh Torch output layouts, complete physical and logical bytes, independent Storage/Version, input invariance and result lifetime after input release. The original eleven Torch provenance predicates and before/after source/build custody checks are mandatory.

Use project.py with --parent-source and --output, then tools/current_runtime/build.py with the generated source/manifest.json and fixed native compiler/linker. Run qualify.py from the pinned Torch environment with --repository, --build, --parent-build, --parent-source, --install-report and --output. The --composed-parent option preserves the exact changed-function/dependency contract and all unrelated parent bytes.

## Recovery checkpoint: execution pending

The previous volatile environment reset before this batch was published. The HIA kernel, projector, source contract and qualifier were reconstructed to their exact SHA-256 identities recorded before the reset. Previous raw build and execution evidence was lost; previous pass summaries are not reused as retained qualification. A fresh cold build, full actual execution and archive readback remain required. This commit does not claim a recovered runtime pass or canonical completion.

archive_evidence.py creates complete build/execution archives and physically reads every member back, checking both length and SHA-256. Its archive readback status does not imply numerical qualification.
