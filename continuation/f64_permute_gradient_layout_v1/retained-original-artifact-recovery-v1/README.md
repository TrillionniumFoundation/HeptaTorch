# Original retained54 artifact recovery

This isolated entry reads only the fixed original failed artifact:
run 51169997646, job 158037060834, head 02a987d24512529204e826da37b507927642925a,
artifact 17602205856, 2,886,010,796 bytes,
SHA256 c1a5c01c5fbfdd53970d4250894fe3f194c85fc33ad2809422335ed049b34662.

It does not rerun a native or Torch process, reexecute the comparator, request the stopped original logs, or change a Git tree, commit or ref. The original failure remains the original outcome.

## Runtime entry

```
python3.12 -I -S -B read_original_retained54.py \
  --input <complete-input.json> --input-sha256 <fixed SHA256> \
  --archive <fresh ZIP path> --output <fresh output directory>
```

The separate `--self-test` mode uses the same input, requires no token and no `--archive`, and tests only byte splitting and path handling. Five Python sources are actually compiled in the workflow preflight. No CPython execution or archive transfer was performed at source-authoring time.

## What is preserved

The reader first records and publishes the complete actual ZIP directory and the complete original scope directory. It then partitions all 28 fixed selectors into observed present and observed absent files. The original complete 54 projections have six fields per row: side, ordinal, name, equal, complete_native and complete_Torch. The smaller four-field collection summaries cannot replace them.

Original projections are transferred first. Their complete objects are compared without numeric or address normalization, solely to enumerate the original differences and independently confirm the already recorded equality flags. This diagnostic analysis does not grant numerical qualification.

The collection, three processes' intent/runner/stdout/stderr, child/suite reports, qualification console, original native and reference readbacks, full original comparison and full comparison-retention bytes are retained when present. The entry does not assume that native suite-progress or a different producer's process.json exists. A missing file is recorded as absent, never inferred to be successful.

Large files are streamed, with whole EOF/CRC validation and independent whole-file readback. They are not loaded as duplicate large JSON objects. Their complete raw bytes are posted in UTF-8-safe parts no larger than 600,000 bytes. Each Git blob is independently fetched and compared byte for byte with all three identities. Original path, inode, device and timestamp facts remain unchanged in original bytes; recovered identities are additional records.

## How to retrieve the result

The workflow artifact name contains the immutable final manifest-index blob SHA. Fetch that blob by SHA from this repository. It identifies all parts of the complete transfer manifest. That manifest identifies each original file's complete per-file part manifest, which supplies ordered offsets and the exact raw-part identities. Concatenating those raw parts recreates the original file bytes; do not serialize parsed JSON as a replacement.

The final API-request ledger is separately preserved to keep the final index small. Complete local files, receipts, stdout/stderr, final index and manifest are uploaded even when a transport or original-file identity check fails. A nonzero transport result remains nonzero.

## Bounded transport

The original ZIP size and digest are exact. Independent upper limits are 4 GiB for the archive, 3 GiB for selected original files in total, 2 GiB for one selected original file, and 100,000 directory entries. These are limits, not claims about currently unobserved contents. Actual declared sizes are preserved before a selected-size refusal. Free disk is checked before download and before each selected file, including room for complete API readbacks. The whole projection/metadata analysis has its own 32 MiB parse bound.

There is one archive download attempt, no automatic API retry, and at least one second between immutable POST requests. The workflow is bounded to 330 minutes, with 2,400 seconds for the archive and 14,400 seconds for blob publication. The streaming body reserves 300 seconds for a complete failure manifest. Authentication is used only for the fixed repository Actions metadata and immutable Git blob API; the redirected storage request has no Authorization header.

## Source derivation

The program preserves 19 entire donor helpers, including authentication, redirect handling, download, immutable creation/readback, byte splitting and path checks. Twelve of them are also byte-for-byte equal to the previously successful fixed original-ZIP reader. The source package includes eight complete program edits, six complete workflow edits, full before/after/inverse files, fixed inputs and a reproducible hosted JavaScript derivation. The 257 source checks are not an actual Python, native, Torch or network result.
