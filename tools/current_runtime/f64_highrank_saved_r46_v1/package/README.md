# F64 high-rank Saved and retained-gradient correction

This package contains a two-function native HIA correction over the frozen cumulative 4,148-function source. The corrected executable is 15,798,272 bytes, SHA-256:

`ac781dca98dc53640d99775878fd9a553ef22b0a657d438a47c50f79efcf8123`

The original F64 338 controls, F32 221 plus 112 controls, Saved 204 controls, and 42 inline Saved-message controls passed on this executable. The original 72 controls are a component of the 338 controls; they are not an additional independent total. Complete reports, input controllers, workers, Owner observations, replay frames, source transformations, and process streams are preserved in the evidence archives.

## The correction

`r41_selfmul_saved_check` previously performed a retained-gradient capture before reporting a Saved-version or released-input failure. The cumulative high-rank route then performed another capture for opcode 58, while its completion marker also allowed opcode 57 to retain state that the original controls require to roll back.

The corrected function checks the descriptor dtype before this semantic-error capture. F64 uses the original pure Saved/released check. The existing opcode-58 wrapper owns the single retained-gradient capture. Ordinary F64 opcode 57 follows its atomic rollback path. The original F32 capture, cleanup, and verified-marker blocks are byte-identical.

`f64partial_saved_failure_source_r46_v1` now checks the inline rank bound before invoking the typed F64 DAG validator. Rank-5 and rank-64 nodes use the original Saved-source fallback. This prevents a diagnostic query from replacing the intended public RuntimeError with a native status-9 error. The inline message and witness behavior remains covered by the original fixed 42 controls.

The change is restricted to these two complete function bodies and the corresponding manifest hashes. No function is added or moved. The other 4,146 bodies, all ABIs, unit owners, imports and exports, and all 14 resource limits remain unchanged. The active 14-file Python client is copied exactly from the parent. No case identifiers, relaxed tolerances, or Python/Torch runtime implementations are introduced.

## Recorded results and scope

| Evidence | Corrected executable result | Client and coverage |
|---|---:|---|
| Original F64 selection | 234/234 | Original client; 33 sessions |
| Original F64 Owner | 16/16 | Actual Torch comparisons, all eight 84-word tables, release and raw wire replay |
| Original F64 protocol | 16/16 | Rollback, lifetime, and full replay |
| Original F64 regression | 72/72 | Layout 16, boundary 24, domain-view 16, domain-leaf 16; lifetime and replay 72/72 |
| Original F32 regression | 221/221 | Partition 177, protocol 30, stale 14 |
| Additional original F32 controls | 112/112 | Consumers 32, positions 48, reductions 32 |
| Original Saved controls | 204/204 | Actual numeric comparisons 168 and protocol 36; all 24 failed opcode-57 controls preserve exact Owner pointer and bytes |
| Inline Saved messages | 42/42 | 5,460 compared fields, 168 Owner audits, 42 full fresh replays |
| Public source reconstruction | Passed | All 62 files and all 14 active-client files physically reversed |
| Public cold build | Passed | 44 real compiler processes and one real linker process; 45 ELF products and the complete link request match the qualified build |

The first 266 F64 controls were executed independently by the structure agent. That execution explicitly reuses the already completed 72 on the same executable. All 1,403 files of the 72-control evidence tree were read and bound before and after the combined 338 qualification. No prior-image result is borrowed.

The baseline comparison is retained verbatim:

| Frozen prior executable | Original boundary 24 | Original domain-leaf 16 | Combined original 40 |
|---|---:|---:|---:|
| Partial 4073, `4b52abe7…` | 24/24 | 14/16 | 38/40 |
| Cumulative 4139, `3f48e92f…` | 20/24 | 4/16 | 24/40 |
| Cumulative 4148, `afb549a5…` | 20/24 | 4/16 | 24/40 |
| Corrected 4148, `ac781dca…` | 24/24 | 16/16 | 40/40 |

On the two cumulative parents, four failures changed the Owner pointer and raw bytes after failed atomic opcode 57; ten showed a duplicate retained-gradient contribution; two replaced RuntimeError with NativeError during error-message lookup. The independent 4073 partial executable showed only the two message-lookup failures. These original failures remain failures in the archived reports.

An initial F32 outer adapter stopped during source admission because a historical source proof omitted the `limits` dictionary. The successor reads and verifies the exact original builder's actual `LIMITS` instead. Every original numerical controller and assertion remains unchanged. The failed admission record is included, and no numerical cases from that failed preflight are counted.

Three initial archive processes also stopped at a path-order comparison after writing their archives. The corrected archive verifier compares the same exact membership using a single canonical ordering, reads every member again, and verifies all source bytes and all nine stat fields. It reuses the original archive bytes without recompression. Both failed and successful process authorities remain recorded; this archive correction does not rerun or alter any numerical test.

## Reconstruct and build

Use an isolated standard-library Python process. All output directories must be fresh. The package verifies every input against `SOURCE_INPUTS.json`, whose SHA-256 is:

`b87e18dbfe674f78579ae74fce4e0ce25d59fe9d4ec894199d350e72076fb0a3`

```sh
python3 -I -B -S /absolute/package/reconstruct.py \
  --inputs-sha256 b87e18dbfe674f78579ae74fce4e0ce25d59fe9d4ec894199d350e72076fb0a3 \
  --output /absolute/fresh-reconstructed

python3 -I -B -S /absolute/package/build.py \
  --inputs-sha256 b87e18dbfe674f78579ae74fce4e0ce25d59fe9d4ec894199d350e72076fb0a3 \
  --reconstructed /absolute/fresh-reconstructed \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --output /absolute/fresh-cold
```

The source archive is self-contained: it includes the frozen 62-file parent, its active client14, and the separately pinned original opcode-57 client14. An optional `--base-source` argument checks an existing parent directory against every original byte. Reconstruction writes the complete candidate, physical inverse directories, and a source report.

The compiler must be 729,088 bytes with SHA-256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`. The linker must be 450,560 bytes with SHA-256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. Exact snapshots are present in the cold-build evidence. The entry point accepts explicit paths and rejects different bytes.

The cold entry point executes all 45 processes, reads every full input and output stream, verifies all 45 resulting ELF files, independently reconstructs the complete link request, counts 21,193 ELF RELA external calls, and checks every fixed resource limit. It makes no new behavioral claim.

## Execute the original 72 controls

```sh
python3 -I -B -S /absolute/package/run.py \
  --mode original72 \
  --inputs-sha256 b87e18dbfe674f78579ae74fce4e0ce25d59fe9d4ec894199d350e72076fb0a3 \
  --reconstructed /absolute/fresh-reconstructed \
  --native /absolute/fresh-cold/native/heptatorch \
  --output /absolute/fresh-original72
```

This executes the original unmodified 99-file control package with the original opcode-57 client. The numerical, Owner, error, lifetime, and raw replay predicates must all pass. `--mode verify` verifies and extracts the same packet without running the native tests. The recorded public execution used this verify mode after its actual cold build; it does not duplicate or relabel the completed numerical run.

## Verify and inspect all evidence

```sh
python3 -I -B -S /absolute/package/verify_evidence.py \
  --inputs-sha256 PUBLISHED_INPUTS_JSON_SHA256 \
  --output /absolute/fresh-evidence-verification \
  --extract
```

Use the complete `INPUTS.json` SHA-256 from the release handoff or publish inventory. This is a different index from the stable source-only index above. Verification checks exact package membership, all file hashes, every archive member, the captured complete process authorities and streams, and the recorded qualification scope. `--extract` writes only verified regular members into a fresh directory. Omit it to verify without extracting.

`ARCHIVES.json` maps each evidence archive to its complete member inventory. The inventories retain original paths, byte counts, SHA-256 hashes, and the nine recorded stat fields. The archive groups contain:

- The six original baseline runs on three images, the original failed cumulative F64 report, and the failed F32 preflight.
- The final original72, messages42, Saved204, and F32 333 executions, their original workers, bindings, comparisons, Owner observations, frames, and replays.
- The independent final266 execution, the combined original338 report, and its complete binding and reuse proof.
- The private source transformation, full before/after bodies, all inverse files, and every private cold artifact.
- The actual public reconstruction and cold execution, every product and stream, and the original72 packet verification.

Captured build and test authorities require exit zero, complete output, durable output, and confirmed terminal publication. Failed baseline and preflight authorities retain their actual nonzero exit codes. `AUTHORITIES.json` explicitly identifies these cases.

This packet qualifies the groups listed above on this executable. It does not transfer other 4073, 4139, or 4148 qualifications to this image, promote the default profile, or complete the full PyTorch rewrite. The production registry remains 0/2590 native entries, 0/688 derivatives, and 0/17 subsystems.
