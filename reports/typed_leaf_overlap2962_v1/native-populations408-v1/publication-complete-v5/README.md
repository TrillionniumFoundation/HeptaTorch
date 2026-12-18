# Completed independent publication readback

The ordinary Git publication actually succeeded at commit
`f90f4b2143f8886f8bdb288e398511fa41898036`. Its immutable parent is
`819525100c6a30000da53d153f7d9e9923e08de5`; the tree is
`29395807fdec0e3f36e1dc12c1b6a303aa4fc512`.

The durable process `1a287eaaf62-774e-4869` exited 0 with all 584 stdout
bytes and 0 stderr bytes read through EOF, no timeout and no cancellation.
The publisher used 147 ordinary Git commands and no REST calls, preserved
all 63,900 parent tree entries except its explicitly owned updates, and
used a normal non-force push. Every newly owned Git blob was read completely
before constructing the new tree; the entire candidate tree was compared
with the complete base plus the exact owned entries.

After the successful push, an independent GitHub connector read every one
of the 133 final-commit blobs as base64. All 5,250,764 decoded bytes matched
their whole lengths, SHA-256 hashes and Git blob IDs. The independent check
also replayed every complete 108/216/84 fixture and wrapper source inverse,
read every source-check gzip through CRC and EOF, and checked all 27 source
manifest files including modes. The 390-member original failed-v4 process
archive was read completely through ZIP CRC/EOF and every member SHA-256
and mode was checked. Its real 120-second write-tree timeout, exit -9 and
the fact that no ref change had been requested remain intact.

`independent-readback.json` records all 133 expected and verified entries.
`verify-raw-readback.py` is the exact independent verifier executed against
the six complete GitHub response packets retained in the execution workspace.
Those packets contain already-published file bytes and are not duplicated
here; the commit and all per-file hashes are recorded in the report.
The original publisher report deliberately retains its earlier
`PENDING_INDEPENDENT_REMOTE_READBACK` status; this later proof supplies the
completed readback without rewriting that historical original.

This checkpoint closes publication custody for these source inputs and
original process logs. It executes no new HIA, native or Torch workload and
grants no new numerical qualification. The separate 408 numerical terminals
remain the evidence for their original executions. The complete 408 raw
numerical corpus and full PyTorch acceptance remain separately tracked.
