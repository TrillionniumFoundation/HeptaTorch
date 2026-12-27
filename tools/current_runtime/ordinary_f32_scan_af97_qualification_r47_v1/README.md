# af97 qualification records

This package preserves and verifies the recorded results for native image
`af97b8761f833663feaa6604e8788dc8e4e010cf9937b3713f1bbec728f5bf87`
(16,601,088 bytes). It contains **record verification only**. It never executes
the compiler, linker, native image, Torch, or a SOURCE admission.

The implementation is published separately in
`tools/current_runtime/ordinary_f32_scan_nograd_lean_r47_v1`. This package
does not provide a native binary or replace the development profile.

## Recorded results

| Population | Recorded result | Boundary |
|---|---:|---|
| Original 19 groups | 3,918 / 3,918 | 19 captures and 12 original comparisons; 93 complete control/request/runtime inverses |
| Original dtype groups, canonical client | 680 + 444 + 1,464 matched | Same af97 image and its frozen canonical 14 files |
| Original dtype groups, matching client | 680 + 444 + 1,464 matched | Same af97 image and its frozen matching 14 files |

The six dtype jobs contain 83,580 complete wire frames and 14,248 Owner reads.
The original all680 outer stderr is preserved: 337 bytes for the canonical
client and 328 bytes for the matching client. These are the first ComplexHalf
allocation warnings. The complete category/message alignment record is retained;
the original per-fill warning assertions have not been filtered or changed.

Original test populations, comparison functions, resource limits, Owner checks,
and wire replay records remain byte-exact. The Frac168 three-frame control
adapter and Messages42 single-link reference provenance remain explicit.
Historical failures—including the old six Mish failures, the ELU ENOSPC unknown
execution and its independent recovery, and prior failed collectors—remain
unchanged. Their identities are not recast as successful executions.

No full PyTorch acceptance or new SOURCE qualification is claimed.
The two recorded suites refer to this one image; they are not a sum of results
borrowed from other images.

## Complete byte preservation

The archive represents **124,118 original file paths / 2,595,149,474 bytes** as
63,265 distinct byte contents. It preserves all 219 frozen logical handoff
records and all 610 original transport fragments, the complete current 37
test-output roots, original outer process files, and preparation/collection
metadata. This includes raw Owner snapshots, requests, responses, frame logs,
warnings, full comparison reports, and historical failure records.

`STREAMS.json` binds the full original-path index and an object stream. Both
use XZ followed by Base64; every physical chunk is at most 900,000 ASCII/UTF8
bytes. Identical contents are stored once, while every original path retains
its byte length, SHA256, Git blob SHA1, and object mapping. No data sampling,
text normalization, or lossy JSON rewriting is used.

The verifier checks exact package membership, all chunk identities, canonical
Base64, complete single XZ streams, each object header/body, every original
path mapping, all 219/610 original transport inverses, and original process
exit/witness and full stream records. Missing, duplicate, truncated, extra,
or mismatched data causes failure.

Historical absolute paths are provenance labels. They are not read on the
verifying machine and are never overwritten.

## Declared local verification

From the repository root:

```sh
python3 -I -S -B tools/current_runtime/ordinary_f32_scan_af97_qualification_r47_v1/verify_records.py --output build/af97-qualification-records
```

The declared outer budget is 1,200 seconds and 2 GiB. The default verifier
streams the exact byte reconstruction and writes a small `REPORT.json`;
it does not require another 2.6 GB extracted copy. The output directory must
not exist and must be outside this immutable package.

Add `--write-index` to write the complete original-path identity index.
Add `--extract-originals` to materialize all exact original bytes beneath
`OUTPUT/original-files/home/qq/...`. Extraction requires at least 2.6 GB
additional space. It recreates byte contents, not historical inode, timestamp,
link-count, or physical execution identities.

Meaningful rejection checks are available separately:

```sh
python3 -I -S -B tools/current_runtime/ordinary_f32_scan_af97_qualification_r47_v1/test_record_verifier.py --output build/af97-record-verifier-checks
```

A successful local report is **PASS_EXACT_RECORD_RECONSTRUCTION**. It confirms
the frozen record package, not a new native run. See `QUALIFICATION.json` for
the exact original report and image identities.

## Preserved packaging correction

The first record-verifier run completed byte reconstruction and then rejected a
packaging schema assumption: raw `exit.json` has no `state` field. That field and
`terminal_publication_confirmed` belong to the recorded API status. Version 2
checks the exact raw exit fields against the original API status, then checks
those API terminal fields separately. The first full1, all six raw process files,
whole verifier/qualification changes, and the original manifest/lock are retained
under `history/` and `PACKAGING_REVISION.json`. Archive contents, native results,
original comparison predicates, and execution budgets are unchanged.
