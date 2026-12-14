# Complete original reference bytes from a compressed carrier

The original dimensions reference contains 355,121,195 bytes and 135,318
records. Expanding it together with every historical source and cold-build
file requires 503,954,724 bytes. This reader checks the complete existing
16,206,776-byte CAS archive with bounded 1 MiB payload reads and no expanded
member files. It does not replace the original semantic or native gates.

The first actual full traversal passed: all 297 unique objects, containing
445,637,001 bytes, reproduce the exact SHA-256 and Git blob identities for
all 529 logical files. Every original logical path and permission mode stays
in the independently pinned original catalog. The new physical inputs are
identified as compressed carriers; historical inode, path, or process
provenance is not asserted to have been observed again.

The complete compressed file is checked before and after traversal. The
catalog and manifest must have fixed caller-supplied identities. Every CAS
member must be an ordinary read-only object with the exact declared length,
SHA-256 and Git blob SHA-1. Repeated, missing, extra, linked, sparse or renamed
objects fail. Logical catalog aliases must agree on complete content identity.
The complete logical and unique file/byte totals must equal both original
manifests. A failure never produces a successful result file.

An optional programmatic consumer receives every byte of a named member while
the reader independently hashes its full content. Consumer failure propagates;
it cannot replace the full object census or declare unconsumed bytes valid.
This provides a storage interface for a subsequent explicit reference-reader
migration. The original dims numerical gate has not yet been connected to
this interface, and no current-image native qualification is transferred.

## Run against the original archive

Join the two original volumes in their declared order, preserving their full
bytes. The existing split manifest, catalog and volumes are in
`evidence/rankn-i64-dims1409-source-cold-archive-split-20261212` at source commit
`a344a305da3480344ab3e10adb5d436da65cc476`. The joined archive must have SHA-256
`9ad1c795a373a570bc7b89a5057ad4099d51edf79d9ae35b7d151f4a9f4e5629`.

```sh
python3 -I -S -B tools/reference_cas_stream_v1/verify.py \
  --archive /absolute/original.tar.xz \
  --catalog /absolute/complete-members.json \
  --manifest /absolute/split-manifest.json \
  --expected-manifest-sha256 04edc97d98999106d38372b2be98e2f45d23487dcd965d1bdc3010c598198c33 \
  --output /absolute/new-carrier-report.json

python3 -I -S -B tools/reference_cas_stream_v1/controls.py \
  --output /absolute/new-controls-report.json
```

The controls execute one complete positive archive and 22 refusals. Their
fixture manifests are rebound deliberately, so member corruption, census,
mode and consumer controls exercise those predicates beyond the outer archive
checksum. The actual original archive and the fixture results have separate
reports and original stdout/stderr/process receipts under `reports/`.

This implementation currently accepts the named dimensions archive schema.
Other historical archives require explicit format admission. It runs no Torch,
HIA interpreter or native model and claims no new operator, autograd, OOM,
accelerator, Original35 or full-PyTorch acceptance.
