# Six bounded groups for the complete original auxiliary failure

This separately named receiver preserves all original native failure evidence. It executes no archived code, compiler, native image, Torch operation or numerical replay. The original native failure and its late-invalid expected status `7` stay unchanged.

## Fixed original and observed receiving failure

The original native run is `50103440246`, job `154480867407`, head `307cdedf3d8b4d02f7d1432a6c341af83e3dfe59`. Its four-member artifact is `17142426522`: 1,046,351,107 ZIP bytes, SHA256 `25942e204ee5fd0cc50e56fb02a04ea59a7b5d0ec1b220f27d7f11a531f57b2d`.

The original whole ZIP, complete TAR, every archive member, all 639 source pins, all 657 original archive selections, and the complete 21-field native archive receipt remain mandatory. Missing outputs are derived from the entire original manifest. Complete raw reports and process streams remain files; parsed observations never replace them or invent a post-failure Owner state.

The previous receiver run `50125318033`, job `154557988244`, head `41399a5837863cabe937d56a56b1b7e1388ec7dd`, passed the archive checks and failed its pre-packing budget. Its complete actual census contains **1,078 files / 271,120,489 bytes**, exceeding three 64 MiB bundles. The whole 101,001-byte official log, 325,985-byte census and entire artifact-list API are fixed files in this namespace.

That API lists failed-preparation artifact `17152066714`, 51,464,694 ZIP bytes, SHA256 `4292e276b3ff80996c7741eb752c9421eb51fee89513e4530dd8a0719cebb372`. This source work has not downloaded or inspected that artifact's contents. The new preparation repeats the original authenticated full ZIP/TAR chain instead of assuming that failed artifact can substitute for it.

## Exact whole-file grouping

Files are sorted by their exact paths. Each complete file fits into the current group or begins the next one. No file is split across groups, dropped or truncated. Empty files remain indexed. Each group has an independent complete SHA256 digest, and the ordered concatenation of all groups has a global digest over every original byte.

| Group | Whole files | Original bytes | At most 1 MiB parts |
|---|---:|---:|---:|
| 0 | 9 | 53,497,922 | 52 |
| 1 | 9 | 19,587,787 | 19 |
| 2 | 28 | 60,939,221 | 59 |
| 3 | 175 | 58,912,515 | 57 |
| 4 | 435 | 63,948,939 | 61 |
| 5 | 422 | 14,234,105 | 14 |
| **Complete** | **1,078** | **271,120,489** | **262** |

The original 2,048 selected-file ceiling remains; the three original ZIP metadata files are counted separately. Each group retains the original 64 MiB ceiling and at most 64 part jobs. Six explicit matrices avoid a single matrix exceeding 256 jobs. Every official job page is read, including the complete current prepare/part identities.

There are **seven independent preparation artifacts**. The master retains all selected original files, source custody, metadata and full preparation reports. Each of six sibling group artifacts contains its assigned complete raw files, its one complete bundle, the full common manifest and receipt, and complete current receiver sources. Three original ZIP metadata files are explicitly replicated so each group can independently recheck the whole original manifest and all 21 receipt fields. They are still counted only once in the unique global payload.

Every artifact separately retains the original 512 MiB uncompressed limit, 256 MiB ordinary-member limit and 2,304-member limit. The master never contains the group directories or bundles. All final inventories include the two root index reports before upload. This is a physical split into bounded artifacts, not a larger combined artifact limit.

## Files, CLI and scope

The receiver is `tools/scoped_main_typed_triangle_aux_grouped_parts_v1/receive.py`; its whole physical parent remains unchanged under `tools/scoped_main_typed_triangle_aux_failure_parts_v1/`.

Preparation uses:

```text
python3.12 -I -S -B tools/scoped_main_typed_triangle_aux_grouped_parts_v1/receive.py --phase prepare --output PREPARATION/evidence --group-root PREPARATION/groups --zip PREPARATION/download.zip
```

The master upload is exactly `PREPARATION/evidence`. Group uploads are exactly `PREPARATION/groups/group-000` through `group-005`. The fresh group root must be a sibling of evidence; the complete downloaded ZIP stays outside both artifact trees.

A part invocation uses `--phase part --group GROUP --index LOCAL_INDEX`, plus `--prepared-artifact`, `--prepared-sha256`, `--master-artifact`, `--master-sha256`, `--manifest-sha256`, `--output` and `--zip`. The output and ZIP are fresh sibling paths. Official run ID, attempt, head and workflow are exact. The previously observed aggregate `queued` or `in_progress` state is allowed while the actual full preparation job must be completed and successful. The complete current part-job identity and both finalized artifact identities are retained.

Each part reads its entire group ZIP through every CRC and EOF, with exact ordinary member names, unique canonical paths and a complete inventory. It rechecks the full group hash, every whole assigned file, every local interval, all source copies and the complete global selection. The original manifest re-derives all selected files and source pins. A successful part explicitly states that other groups' bytes were not read there. Full receiving completion requires every declared part from all six groups, all full file identities and the global stream hash. Partial Owner data are not interpreted.

## Nested original filenames remain whole

The actual census contains `original-files/reference/evidence/domain-reference/readback.json`, 21,380 bytes, SHA256 `1edda5f5c3859590f5f90831281550f6b90bcec789b811baacb01fd67f3efb6c`. The predecessor inventory helper would incorrectly treat this nested original file as its own index.

Only `payload-plan.json` and `readback.json` at the artifact root are self-index reports. Nested original names remain ordinary complete files. Root self-index collisions, directory/file aliases, duplicate or noncanonical paths, symlinks and special members remain refused. This is the only basename rule narrowed; all original raw contents are retained.

## Workflow and verification

The separate workflow is `.github/workflows/hia-scoped-main-typed-triangle-aux-grouped-parts.yml`. It retains the complete historical source guard and original artifact-finalization program, then adds the new whole-source/workflow inverse gate and `controls.py`. The preparation and each part job retain their original 30-minute limits. Each matrix retains the original maximum parallelism of eight. No native, compiler, reference or experiment budget changes.

Master and group uploads run on success or failure, each with one retry and an actual finalized artifact ID/digest. Every part matrix requires successful complete preparation. Failed parsing, grouping, inventory validation or upload cannot become a successful partial receiving claim.

The source ledger contains complete original receiver, contract and README text; every edit, stage identity and exact position; both whole inverse forms; and all complete unchanged qualified definitions, including nested functions. Original source and workflow ledgers stay physical inputs and their entire original source guard still runs. The new workflow also has its full original parent and reversible derivation.

The new Python controls cover the complete observed grouping metadata, exact 64 MiB and empty-file boundaries, duplicate/missing/path/type refusals, root versus nested index filenames, symlinks, ZIP member kinds, canonical aliases, CRC/EOF and unchanged bounds. Synthetic metadata and ZIP controls are expressly separate from real original artifact bytes. These Python controls and the new receiver have not been executed by this source author; they execute in the actual workflow source gate. Any separately executed JavaScript source checks are labelled as such.

This package is source-only until actual CI. Prior native or cold results, group-size calculations and individually completed parts confer no new application or PyTorch qualification.
