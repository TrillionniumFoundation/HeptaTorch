# Complete H clean-checkout run and independent restoration

A fresh sparse Git checkout of fdd6b11a809a2d3ce9505c4045cc6d9f3537f8ae
ran the unchanged standalone public Make entry. It restored all 69 fixed build
inputs, staged all 182 pinned public inputs, completed the full source chain
and two 31-unit cold builds (64 tool processes), compared all 34 native
products, and passed all 363 original public cases. The actual native image
is 13,774,848 bytes, SHA-256
393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91.

## Reproduce the public build

~~~sh
make -f tools/current_runtime/fixed3924_basis_v1/Makefile.inc \
  native-f64-matmul-checkout-reproduce \
  HT_F64_MATMUL_CHECKOUT_OUTPUT=/absolute/fresh-output
~~~

The existing D/M entries and profiles remain unchanged. The wrapper stages the
original root Makefile from its complete fixed copy. Original per-phase and
per-tool limits remain unchanged; the surrounding collector adds no total-1200
gate. The repository default runtime remains unchanged.

## Complete retained original trees and upstream closure

The archive retains all 3,544 files in the original actual, control, setup and
source trees: 390,521,208 logical bytes and 2,244 unique content blobs. These
include all restored basis inputs, frozen public sources, generated sources,
cold objects and images, complete native/tool records, numeric reports, raw
inputs and outputs, control streams, setup records and executed driver.

The upstream fixed-basis archive and its full 1,241 transport parts remain
pinned in the already-published entry86359 archive. The driver does not
duplicate that Git archive or the repository .git directory here. Its exact
Git commit, complete original upstream identities, complete restoration
checks and all 69 restored files are retained.

The unchanged original gzip on H is:
  /var/tmp/HeptaTorch-fixed3924-wrapper-H-v2/archive/complete-originals.tar.gz
  44,432,504 bytes
  SHA-256 335326a61f7157d6f3ea792525e968bed5e3dd26dd638a977bf9b09b6fbac717

This packet publishes a lossless XZ representation of the same ENTIRE raw tar:
  raw tar: 272,885,760 bytes
  SHA-256 78bd0e4d7670d1c203ec14f415f7cfecd2973764545fb6882281090f95db1b0c
  XZ: 5,467,400 bytes
  SHA-256 2480aa96f750de56d76589a505cb19af7439ad8c502fccf894fa2184f6189d3b

The gzip container itself remains on H. Full conversion evidence binds the
published XZ to its complete raw tar and every original member.

The original manifest is 1,398,728 bytes, SHA-256
b24325bacde8bca4ba8c3248c70f73a19266de6f6967e133c971b470c6b3922d.
Independent H restoration wrote and checked every original byte and mode,
recorded every new physical identity, and retained its complete 2,027,370-byte
ledger. All independent metadata and executed sources are in the separate
independent transport. Primary subsequently checked the entire XZ, strict
CRC and single EOF, entire raw tar, all 2,244 content blobs, every original
path/mode/byte join, complete public/pair reports, both entire images, all 69
restored basis files and all 182 staged public inputs.

## Restore the complete original and independent records

From this packet directory:

~~~sh
python3 -I -S -B restore-packet.py --output /absolute/fresh-restoration
~~~

The decoder reads every published part, reconstructs both fixed XZ files,
checks complete hashes and stream ends, restores all original bytes and modes,
and writes the complete new-physical-identity ledger. It executes no native
program, Torch, network request or archived Python source.

## Finite scope and preserved failures

The actual H run qualifies the stated finite public source/build/363-case
contract. Restored files have new physical identities and gain no old physical
qualification. This packet does not close original35 or the 17 project gates,
promote the default runtime, or claim the full PyTorch rewrite.

The earlier Primary attempt remains a historical actual pass with incomplete
raw custody after its environment reset. It is already recorded in this
namespace's source publication and provides no authority for the new H run.

An auxiliary metadata-packaging attempt failed before reading inputs because
its script omitted the sys import. The exact source, full 536-byte stderr and
authoritative failed terminal are retained. Its corrected successor used a
new directory and preserves an exact source inverse for the import, directory
and final-newline changes. The actual native run and independent restoration
had already completed successfully.

A local result-receipt write failed with ENOSPC; its exact error is retained
and the unchanged H result was recovered into /run. A slow read-only transfer
controller was later terminated. Its 73 complete local chunk records were
independently reconciled before continuation; no native or restoration job
was cancelled or replayed. Its V8 writes were rolled back, including the
metadata-v2 launch acknowledgement. The exact known request, authoritative
successful job identity and terminal, full stdout/stderr, executed source and
all metadata products are retained. Original client launch-ack bytes are not
claimed retained. No file is missing from the sealed actual or independent
restoration payloads.

## New sealed H portable decoder proof

A subsequent Primary pure-decoder restoration (session 7316) also actually
passed, but its complete physical ledger and the 188,976-byte local proof
archive were lost in a later Primary environment reset. Its original report
and complete client control remain retained. `reset-recovery/` preserves the
old 176-file prepared inventory, exact prior publication manifest, archive
identity and missing-member list. That historical Primary restoration remains
`HISTORICAL_ACTUAL_PASS_WITH_INCOMPLETE_RAW_CUSTODY`; its lost ledger was not
reconstructed or silently replaced. None of the sealed original H native run
or the first H independent-restoration inputs was lost.

The unchanged 9,175-byte public decoder subsequently ran on H in a new
physical output directory. It restored and checked all 3,544 original files
and all 8 independent metadata files, without native, Torch or network
execution. The decoder completed in 27.622284992597997 seconds; its enclosing
sealing driver completed in 28.678011193871498 seconds. The durable H job
`1a2927af845-774e-bc6e` succeeded with exit 0, both EOF streams, exactly 779
stdout bytes and empty stderr. Original decoder timeout 1200 was retained.

The new complete proof archive contains 8 files (2,070,274 logical bytes),
including the entire 2,041,502-byte restored-identity ledger, both executed
sources, exact request, complete decoder streams, terminal and report:

- XZ archive: 195,308 bytes, SHA-256
  `20efd3820dbf3dde74e8d64e972acf8666f2bdea5c435dd60716ee8797372eb7`.
- Manifest: 3,912 bytes, SHA-256
  `dfde486878c2e97a91baf5e960edda8dec979387acba25351884335825aee93a`.

Its four transport parts are in `portable-recovery-H/`. The complete durable
launch request/acknowledgement, authoritative terminal, lossless process
read and full outer stdout/stderr are retained separately there. The result
JSON explicitly named `sealed-result-from-stdout.json` is derived from the
retained complete stdout; it is not labelled a physical copy of H result.json.

Restore this additional proof independently:

~~~sh
python3 -I -S -B restore-portable-proof.py --output /absolute/fresh-proof
~~~

This command verifies both complete metadata archives and all ordinary member
bytes/modes, then joins every new H ledger row to the full original manifest:
exact path, bytes, SHA-256, mode and original physical identity, plus the
separate new regular-file identity. The provided command was actually run on
Primary and passed all 3,544 joins; its full report and client terminal are
retained under `portable-recovery-H/primary-reader/`. It restores metadata
only. Use `restore-packet.py` for all original payload files and the first
independent restoration records. Neither command transfers physical
qualification or starts an archived program.

A publication inventory helper stopped on a comparison that included file
access time. Its exact failed source and terminal are retained. The explicit
successor checks device, inode, mode, link count, byte extent, modification
time and change time, with an exact whole-source inverse. It changes no
native, reference, restoration or qualification predicate.
