# Live activation gate supervision

`run.py` binds a predeclared execution spec, an exact source inverse callback, both actual cold builds, the child qualifier, all explicitly preloaded sources, the original strict capture helpers, and the complete source closure before spawning the worker. All pre-spawn byte snapshots are mode0400. It preserves the complete `identity`, `process`, and `recheck` definitions from the frozen Hard supervisor and verifies their whole definition bytes.

The child owns the shared oracle lock. This wrapper does not acquire that lock a second time. Its explicit timeout includes waiting in the child's lock queue. The eight environment entries require AVX2 and one thread; no ambient environment is inherited.

After the actual child exits and both streams reach EOF, the supervisor records every relative file path, directory, mode, complete byte count and SHA256 in the qualification directory. It verifies that every worker source/build input was prebound, ties strict reference custody to the actual child PID/interpreter/script, rereads the complete pre-spawn inputs, and repeats the entire output census. A failed worker remains a failed worker; its terminal evidence is sealed when available.

The resulting `seal.json` is a live supervisor receipt, not an independent physical or numerical readback. The pure reader must still check the seal, the original supervisor's authoritative terminal/EOF, the whole census, all native frames and Owner records, all original execution predicates, and the complete strict reference custody.

## Invocation

`python -I -S -B run.py --spec SPEC.json --expected-spec-sha256 SHA --expected-supervisor-sha256 SHA --output FRESH_EXTERNAL_DIRECTORY`

The spec schema is `heptatorch.activation-matrix.execution-spec.v1`. It has exactly these fields:

- `label`, `kind` (main, lifecycle, backward-resource or scalar-refusal), and a positive bounded `timeout_seconds`.
- `argv`: the exact child argv, starting with the absolute oracle Python path, `-I`, `-B`, and the absolute qualifier path. The unique `--output` is OUTPUT/qualification. Both build paths, both expected build hashes, the oracle lock and the child's own source pin are mandatory.
- `environment`: PATH=/bin:/usr/bin; LANG=LC_ALL=C.UTF-8; ATEN_CPU_CAPABILITY=avx2; OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=1; TORCHINDUCTOR_CACHE_DIR=OUTPUT/qualification/torchinductor-cache.
- `qualifier` and `source_callback`: repository-relative `path` and full `sha256`. The source callback exports `verify_source(actual_source, bind)`.
- `qualifier_sha_argument`: the child flag naming its own source SHA; supported roles are --expected-qualifier-sha256, --expected-resource-qualifier-sha256 and --expected-scalar-qualifier-sha256.
- `preload_sources`: additional pinned Python modules whose source-only imports form the child closure, such as the matrix cases and the main qualifier used by a resource runner.
- `additional_sources`: pinned non-imported source inputs such as explicit qualifier derivation records.
- `builds`: two ordered records with absolute `directory` and complete build.json `sha256`.
- Exact `source_sha256`, `native_sha256`, and `functions`.
- `expected_report_fields`: exact scoped report schema, PASS status, and required case counts or other gate-specific fields.

No whole PyTorch qualification or historical PASS transfer is claimed. `controls.py` exercises30 production-spec refusals and5 actual physical-census corruptions without starting a child or importing Torch.
