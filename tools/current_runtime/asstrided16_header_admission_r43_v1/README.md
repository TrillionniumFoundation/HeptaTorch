# Original AsStrided16 on the current HIA runtime

This increment repairs source admission for the original 16-case as-strided replay. The exact original numerical and metadata programs now execute successfully on the unchanged `f84698a4` native image.

| Actual native population | Cases | Frames | Original checks |
| --- | ---: | ---: | ---: |
| Copy | 4 | 480 | 2,568 |
| Reduction | 4 | 480 | 2,568 |
| Lane layout | 2 | 240 | 1,284 |
| Branch geometry | 6 | 720 | 3,852 |
| Total | 16 | 1,920 | 10,272 |

The replay also checks 21,892 exact words and 1,860,608 RNG bytes. The native source has 3,950 functions in 42 units. The complete executable SHA-256 is `f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31`.

## Source repair

The old admission stopped before native execution because the current initialization and header-check functions no longer matched its canonical source byte strings. `admission/source/common.py` admits the two exact, independently verified successors:

1. It removes only the complete 194-byte session-mode initializer to recover the pinned canonical `init_state` body, then verifies the complete forward round trip.
2. It checks both complete header wrappers and their predecessor-error propagation. Renaming only the complete `ua2019_state_header` predecessor recovers the pinned canonical `state_header` body.

The other layout and tag functions retain their original whole-body equality checks. `DERIVATION.json` records all eight reversible source edits; the before/after functions and complete wrapper bodies are included. The explicit `--repository` argument lets the isolated overlay load the same pinned successor-admission helper from its qualified source tree.

The original `qualify.py`, `worker.py`, `sources.json`, and their numerical assertions are unchanged. The final actual report retains complete source-admission records, input identities and each original suite's result. The first source-admission failure remains in `execution/ORIGINAL_FAILURE.json`.

## Replay

With the exact qualification source/reference tree and the pinned native build available, run:

```sh
python3.12 -I -S -B admission/source/qualify.py \
  --repository /absolute/path/to/qualified-source-tree \
  --build-directory /absolute/path/to/pinned-f846-build \
  --expected-build-sha256 e59cf1f605a72463297760ba030859fec6ea525f0be276d8d06b8be931f9ac28 \
  --reference-directory /absolute/path/to/original16-references \
  --output /absolute/path/to/fresh-asstrided16-output
```

The executed arguments and supervising controller are preserved under `execution`. The full fence covered 19,130 input files, 1,871,234,904 bytes, exact membership and all nine physical identity fields before and after execution. The authoritative process exited zero with complete durable output and a confirmed terminal result.

## Evidence scope

This publication contains every admission source file, complete original/final reports and the process record. Full binary owner/wire output remains in the operator run and its complete captured archive, identified by `ROOT_QUALIFICATION.json`; this source capsule does not assert a public raw-output archive or include the 19,130 parent input files.

The separately evolving public `tests/current_runtime_asstrided/common.py` has a different whole-file parent, so this exact qualified overlay remains isolated. Overall original35 qualification and default-runtime promotion retain their separate gates. Full PyTorch rewrite completion remains open.
