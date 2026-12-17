# Shared2662 independent portable cold build

The workflow `.github/workflows/hia-unified2662-portable.yml` restores the complete,
pinned shared2662 capsule from the triggering Git commit on a fresh GitHub-hosted
Ubuntu 24.04 x86_64 runner. It executes the capsule's unchanged `restore.py` and
`rebuild.py`; the latter partitions the HIA aggregate into 51 units, invokes the
included native compiler and linker, and compares every one of the 160 products
with the pinned original inventory. The resulting native image must have SHA256
`631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de`.

All project inputs come from the 207-file capsule or the fresh partition. The
runner supplies Linux, Python 3.12 and its standard library. The capsule includes
fixed native compiler and linker binaries; this workflow does not rebuild those
tools from their source. The complete historical 20-stage source lineage reader
has additional donor inputs and is a separate qualification.

The workflow records the actual commit, run, attempt, host architecture, Python
version and exact manifest. It preserves the entire restored input tree, fresh
output tree, original process supervisor's requests and receipts, stdout/stderr,
and full comparison reports as an Actions artifact, including on failure. An
upload failure remains a workflow failure. The artifact retention is 14 days;
reviewed run evidence can subsequently be committed as a durable archive.

The workflow runs on explicit dispatch and on changes to its own file or the
capsule's manifest, payload, restorer or rebuilder on main. It has no scheduled
trigger. Checkout and artifact upload use reviewed official action commits with
read-only repository permissions and no persisted checkout credential.

## Acceptance boundary

Success establishes an independent portable cold build and complete product-byte
equality for this exact shared2662 image. It does not establish numerical tensor
behavior on the runner, all original 35 gates, public registry coverage, default
runtime promotion, toolchain bootstrapping, GPU execution, or full PyTorch
compatibility. The prior numerical gates remain bound to their actual images
and actual reference environments. A source-only workflow publication is not a
successful CI execution; the actual run, process results and artifact must be
read before reporting CI qualification.
