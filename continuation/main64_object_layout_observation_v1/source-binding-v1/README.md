# Independent observing-builder SOURCE materialization

This component creates a separate, explicitly admitted source copy containing the reviewed ELF-observing builder. It does not create a workflow, compile an object, invoke the linker, or change the old cold driver.

## Exact scope

The frozen parent is the original Conv-pair 4396 SOURCE/cold chain. Parent source remains at PARENT/conv/source82, with separate merged clients at PARENT/conv/client14. The new output must be PARENT/observing-source.

The output contains source82/ with all 82 complete source files, plus SOURCE-ADMISSION.json. Only tools/current_runtime/build.py changes: complete 18,797-byte 75f3101 becomes complete 26,732-byte 05c905d. All 81 other source files are compared byte for byte. The complete 14 client files are read at their original location and preserved.

Runtime remains 1ec5b466f2402fe890af10ad500acdb5b7522af8: 4,396 functions, 44,831 blocks, 208,993 instructions, 64 units and 24,247 source external calls. These are fixed parent identities and SOURCE counts, not new native observations.

## Callable interfaces

There is no CLI or workflow activation.

bind(repository, input_path, input_sha256, retained_root) returns:
(repository, Q, old_fifteen_slot_binding, I, input_fact).

run_source and read_source take those five slots followed by parent_output, output. The latter must equal parent_output / "observing-source".

The unchanged original Q bootstrap enforces actual CPython 3.12 isolated/no-site/no-bytecode execution, BASE3 environment, repository cwd, full original runtime inputs, detached retained checkout and fixed compiler/linker. The new bind verifies the complete union: 420 descriptors, including all original 413, 61 Python files and 74,093,187 bytes. Original retained68 and all14 limits remain exact.

The complete-file and Python compile gates are executable code for a future actual caller. This hosted review did not execute them.

## Admission order

1. Require both cold directories and original process directories/receipts absent.
2. Call unchanged Q.source_state(*old[:13], parent_output, *old[13:]), including its complete original SOURCE parent readers. Preserve its entire return value separately.
3. Read every original82 body and all14 client bodies. Materialize independent82 with the original exclusive, fsynced, full-readback writer.
4. Re-read complete original SOURCE state. Verify exact physical memberships, all81 unchanged files, and the complete two-literal builder forward/inverse derivation.
5. Load each builder at its physical tools/current_runtime/build.py path. Require its computed ROOT to equal its source82 root. Verify the complete same inspector at that root, same tool hashes and all14 limits.
6. Invoke original AdamW check_sources over both physical roots. This calls unchanged original builder SOURCE checks for aggregate/units, signatures/effects, ownership, imports, DAG and budgets. Require identical64 unit bodies, summaries and24,247 external calls.
7. Save complete old state, old/new82 identities, all14 client identities, physical facts, driver derivation, both gate results and retained/toolchain identities. Repeat no-cold checks immediately before exclusive admission save.
8. Independently reread the entire admission and recalculate its exact bytes/value.

The receipt distinguishes creation-order guards from later reads. read_source does not claim cold directories remain absent after admitted builds. Future callers must complete run_source and read_source before either builder.

Frozen Q currently calculates SOURCE state after its entire command loop. This component neither alters Q nor overrides source_state. Future cold successors must insert admission before original cold-directory creation, then use the explicit observing root with unchanged P.builder_argv.

## Failures and remaining boundaries

Materialization/admission failures are SOURCE evidence failures. The component never invents a linker exit or replaces streams; a secondary failure writing evidence preserves the primary exception.

The observer is reused byte for byte. Its parsing errors remain independent diagnostic values, preserving original link execution, exit and streams. This component does not read or reconstruct48 missing object bodies.

Admission's complete-reader cap is64 MiB. Existing4 MiB build-report readers,64 MiB cold-report readers,2 MiB console bound,330-second builders,120-second tools and all14 limits are unchanged. Additional IO and actual64-object layout size are unmeasured.

A future separately pinned Q/input, W, preflight and transport must explicitly adopt the new root and admission. Both actual build.json originals remain separate retained artifacts. Lossless gzip transport is a separate component; this package changes no emitter and claims no actual4 MiB or2 MiB fit.

## Review and placement

Sealed JavaScript API: Function(entryRaw)()(IO,H), using complete immutable Git reads and three identities. It reproduced1,628 checks/16 whole files/904,366 bytes: complete builder inverse, small Python interfaces and420-descriptor union. It did not reread74 MB or any large aggregate.

At fixed8ba3378a230276ff7ac064ae953a826b3c00291e, all419 existing runtime paths matched exact blobs. Materializer is the only new runtime path; input/derivation/review records are additional publication files. Root must refresh the publication lease.

No CPython, SOURCE materialization, compilation, native/numerical result, compatibility result or old-image qualification is transferred.
