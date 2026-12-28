# Portable R51 execution evidence

`PORTABLE_BUILD.tar.xz` preserves the actual fresh restore and cold build of
`runtime/retained_cast_r51`, including the complete entry report, source index,
all 65 compiler/linker records, stderr files and outer process records. Its
member index was verified by reading the entire archive back.

The new execution completed in 73.044 seconds under a 600-second wall limit
and 4-GiB address-space limit, with exit zero and empty stderr. It restored and
rechecked all 110 source/client files, reused no objects, preserved all fourteen
original limits, and reproduced the exact expected native image:

`05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310`

The initial attempt exhausted the executor's temporary filesystem. Its failure
report and streams remain in the archive. The successful execution used a fresh
directory on the workspace filesystem; the initial result was not rewritten.
Selected rebuildable-download/source cleanup identities are retained separately
under `validation/r51-tmp-recovery`.

`CLI_SYNTAX.json` records shell syntax checks for the remote workflow. The
Makefile native target also expanded successfully after fetching the existing
Makefile include files omitted by the local sparse checkout. These syntax checks
do not stand in for a native execution or a completed remote workflow.

`INSTRUCTION_COMPARISON.tar.xz` is a retrospective single-unit compiler control
for the superseded public-command v3 source. The original unit returned compiler
exit 2 and no output. Changing only its two `int.eq` spellings to `compare.eq`
returned exit zero and a 427,456-byte object; the supported `bool.not` instruction
was preserved. This isolates the comparison-spelling defect from the source
count/SSA checks, and does not claim a complete build of either diagnostic unit
in an executable. The final package uses the separately modeled and fully
cold-built command implementation.

Same-image numerical, lifetime and original-case behavior is recorded in
`tools/current_runtime/cast_live_owner_r51_v1`. This package's new entry proof
establishes portable restoration and deterministic cold compilation, without
transferring behavior measured on different images or qualifying full PyTorch.
