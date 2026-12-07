# Complete 898-function shared-image execution

This archive retains one actual successful run of all 27 declared observers
against two fresh cold builds of the same 898-function, 17-object HIA image.
The original nineteen observers and all eight additional matrices (8,536 cases)
completed. The exact execution status is `SCOPED_PASS`, with
`original19_qualification_pending=false` and `full_candidate_qualified=true`.
The full PyTorch rewrite and canonical-runtime qualification remain false.

| Identity | Value |
| --- | --- |
| Source SHA-256 | `bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23` |
| ELF SHA-256 | `5edafda30043f1b9277d7eb5e6e9d3084a08ae8ce170c2d646a1d50df063ea8b` |
| Actual run receipt SHA-256 | `07bf428f3e290b5943efdabe2bebb07cae93467e2aaabbc1217ba8f1e19ae2b5` |
| Retained files | 3,251 |
| Complete member bytes | 684,142,096 |
| XZ bytes in five parts | 34,105,796 |
| Archive SHA-256 | `864ca45d3c85ec7a6d388440a6231261dc11e372e4f6aa6f37863255bc427d88` |

Every member's full bytes, size and mode passed readback verification. The
archive includes all native build requests and responses, executable images,
objects, raw observer streams, actual predecessor runs, oracle provenance,
fixed inputs and executed source snapshots. The separate target-operation wire
review and its source are included under `additional-receipts/`. It reports two
Bool/I64 reciprocal refusals that a subsequent unary extension must explicitly
replace with verified successful successors.

The execution receipt is [summarized here](../../execution.json). The archived
source snapshot precedes the documentation update announcing this result;
the executed source, HIA image and observer code identities are preserved in
the manifest and original run receipt.

From the repository root, verify without extraction or native execution:

```sh
python3 -I -S -B tools/current_runtime/native_integration/archive.py --verify \
  tools/current_runtime/native_view_integration/evidence/qualified-20261207-4686
```

`PASS_ARCHIVE_READBACK_ONLY` is an integrity result. The separate archived
`run.json` records the actual native and oracle execution.
