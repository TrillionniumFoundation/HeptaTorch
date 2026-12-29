# Query 96 transaction guard cost probe, R47 v1

This component measures a native HIA guard before the existing transaction clone. It does not enable a transaction fast path. The executed `make_trial`, `clone_state`, entry, commit, refusal, retry and rollback logic remain active.

## Recorded result

The fresh native build compiled all 64 units and completed all 65 compiler/linker processes successfully in 19.448442571 seconds. The image is 16,769,024 bytes, SHA-256 `14114c46439d015bc0461844eb5f6a574863306fe6dfaefcdd7a153f810b5e2c`. It is 8,192 bytes larger than the bound source-v5 baseline image `83e04701393b98eb0508c4583aafdd7b42d2bea6f56660155e6612f3974668ab`.

The build retained the original 64-unit ABI/DAG and all 14 builder limits, including the 16 MiB image cap. The controller observed POSIX RLIMIT_AS = 4 GiB and retained the original 600-second cold-build timeout. The H operator job did not impose a cgroup memory limit; these records make no cgroup-memory claim.

The ABBA order was baseline, guard, guard, baseline. Each process constructed and released 3,000 tensors, created the same live graph, then executed six blocks of 1,000 queries in action order 2, 3, 3, 2, 2, 3. Thus 24,000 queries were measured, with no reduced descriptor population. Every block compared the entire 2,271,888-byte Owner with its basis. All four runs also passed the exact original final descriptor-only cleanup contract, input-pin checks and clean native exits.

| Query | Baseline mean CPU / query | Guard mean CPU / query | Added CPU / query |
| --- | ---: | ---: | ---: |
| mode 7, action 2 | 1.501667 ms | 1.758333 ms | 0.256667 ms |
| mode 7, action 3 | 0.981667 ms | 1.250000 ms | 0.268333 ms |

Mean wall times were 1.561585 / 1.846660 ms for baseline / guard action 2, and 1.029137 / 1.332618 ms for action 3. These are measurements of this diagnostic sample, not a performance improvement. The original clone still causes approximately 556 minor faults per query. The guard adds a historical descriptor scan; its return value is intentionally ignored in this probe. Admission of the measured basis was checked independently from its complete bytes, but the native guard return was not separately observed.

## Exact source change

`build_probe.py` copies and pins the complete original source82/client14/canonical-client14 envelope. Exactly three of 110 files change:

1. `owners.hepta` gets one call after the existing slots/pool reads plus the appended `QUERY_GUARD.hepta` body.
2. The builder's owners support hash changes to bind that reviewed owners source. All executable builder logic and all limits are unchanged.
3. The manifest's name and owners hash change.

The core runtime hash remains `399b8323c3473cc7abab79a7ddb3405c37d954993975787b196b6a04d1cfda71`. This is a new support-unit build; no previous machine or full-SOURCE qualification is transferred to it.

The guard checks an exact single-record query packet, bounded Owner geometry, next-node range 1..65536, an empty collection queue, bounded tagged descriptor pages, and absence of live view flags. It caches the directory page for each 256-descriptor page. The only calls are the pinned physical-word read primitives. Every guard read is below 2^63 and within the corresponding buffer. A successful guard does not by itself prove the entire public entry read-only or trap-free.

## Model and failure history

The canonical HIA guard is executed by a small CFG interpreter with checked physical-word reads and compared with a separately expressed specification. There are 37 cases: five complete captured Owners, the benchmark basis, action selection and malformed packet controls, geometry and queue limits, missing/out-of-range directory pages, live views at page boundaries, and a full 256-page / 65,535-descriptor case. Eight mutations target the initial page, boundary refresh, view selection, live-row predicate, queue gate, page bound, exclusive end and packet scope. All eight are detected.

The first remote model harness mistakenly read slots/pool from physical offsets 16/24 instead of the backing metadata at 139280/139288. It failed the explicitly expected admission of the benchmark basis. Its executed script and durable failed-job records are retained. The corrected harness passes all 37 cases and eight mutants; the HIA guard bytes were unchanged. A portable path-only/encoding adaptation is included and was rerun separately.

## Contents and reproduction

- `QUERY_GUARD.hepta`: exact compiled guard body.
- `build_probe.py`: exact executed cold-build controller, accepting explicit parent/compiler/linker/output paths.
- `model_guard.py`: portable source model, using the complete compressed Owner fixtures in this component.
- `verify.py`: manifest, build delta, original limits, complete native records and source-model verification.
- `evidence/`: original and changed support inputs, pinned read primitives and complete Owner fixtures.
- `records/cold/`: complete source index, controller report, original build report and all-product identities.
- `records/native/`: all four reports, complete basis/final Owner captures and the ABBA summary.
- `records/jobs/`: durable request/start/exit/stdout/stderr records for the cold build, benchmark and both remote model attempts.

All packaged files are UTF-8. `.xz.b64` stores the exact original XZ bytes in base64; `.zlib.b64` stores the exact JSON bytes compressed with zlib and encoded as base64. No Owner content is replaced by a hash-only or live-only representation.

Run from any directory:

```sh
python3 -I -S -B /path/to/query96_transaction_guard_cost_r47_v1/verify.py
```

The offline verifier reruns the model under the same observed 4 GiB address-space cap. Rebuilding the native image additionally requires the exact baseline 110-file envelope and pinned compiler/linker specified by `build_probe.py`; this component records those pins but does not duplicate the full baseline or toolchain.

## Scope still open

This component does not qualify original3043, full SOURCE, the full PyTorch rewrite, a new rollback mechanism, or an allocation/clone optimization. It establishes the guard's bounded read behavior and measured cost. A subsequent fast path must separately prove every whole-entry write, trap/failure behavior, ownership rule and observable response, then pass fresh native and resource checks.
