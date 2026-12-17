# Split complete evidence for independent uploads

`split_evidence_v1.py` accepts the three files emitted by
[`package_evidence_v1.py`](package_evidence_v1.py). It requires the original
`PASS_COMPLETE_EVIDENCE_TAR_READBACK` record, verifies its complete archive and
manifest hashes, and retains the original PAX archive bytes without extracting
or repacking them. It adds no numerical qualification and executes no native
runtime or Torch code.

```bash
python3 -I -S -B tools/ci/split_evidence_v1.py \
  --archive /path/to/evidence.tar.gz \
  --output /path/to/evidence-parts
```

The original metadata must be adjacent to the archive:

- `evidence.tar.gz.manifest.jsonl.gz`
- `evidence.tar.gz.verification.json`

The output must be fresh and outside the original evidence input tree. An
unsafe destination is refused before creating any directory or report. The
default raw part limit is 96 MiB and the complete archive must fit at most eight
parts. `--part-bytes` permits a smaller limit for offline fixtures, while
retaining the same eight-part maximum.

Every `part-01` through `part-08` directory that exists contains exactly four
files:

| File | Contents |
| --- | --- |
| `archive.part-01.bin` | This part's exact raw archive bytes; its number matches the directory. |
| `original.manifest.jsonl.gz` | The complete unchanged original packager manifest. |
| `original.verification.json` | The complete unchanged original packager verification. |
| `split-manifest.json` | The identical complete source and part index present in every directory. |

The complete index binds all three source files, every part's size, SHA-256 and
offset, and the whole ordered reassembly. The splitter completely rereads every
part and metadata copy, then rechecks the original files' bytes and filesystem
identity. Their original filenames and paths remain in the index. Fixed safe
metadata filenames keep Linux filenames inside the original PAX byte stream.

The successful root `report.json` status is
`PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY`. It includes `part_count` and the
complete split-manifest identity. If `GITHUB_OUTPUT` is set, success also emits
`part_count` and `split_manifest_sha256`. Upload each existing part directory as
a separate artifact. Failures after an admissible output has been created
retain their report. Original inputs are never deleted or rewritten.

Reconstruction requires the identical complete index in every downloaded part,
complete per-part hashes, and the exact offsets. Concatenating the numbered raw
files must reproduce the original archive SHA and size. Preserve the two
original metadata files alongside the reconstructed archive before applying
the independent archive reader.

## Small offline fixture

```bash
python3 -I -S -B tools/ci/test_split_evidence_v1.py \
  --output /tmp/heptatorch-evidence-split-fixture-v1
```

The fixture invokes the actual packager on a small PAX source containing a colon
filename, distinct modes, empty entries and a symbolic link. It verifies full
reassembly, all four members per part, and unchanged originals. Separate
controls refuse a destination inside the original input tree, changed archive
bytes, changed original manifest bytes, a failed packager record, a population
over eight parts, and a changed raw output part. The destination refusal also
checks that the complete original raw tree is unchanged. Complete process
output and every failed fixture are retained.
