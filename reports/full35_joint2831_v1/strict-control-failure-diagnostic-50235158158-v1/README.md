# Read-only original F64 failure diagnostic for joint run 50235158158

This independent diagnostic reads the complete fixed artifact of the failed original joint run. It does not execute an original preparer, compiler, HIA image, Torch, or any archive content. It cannot add numerical qualification.

The original joint run reached the unchanged `strict-two-control-reference` stage after the source gates, fixed reference environment and both reference snapshots. The original strict child stderr has not yet been retrieved at this checkpoint. Its failure cause remains open.

The earlier desktop read-only download job `1a287d6fd96-774e-47d3` ended with exit 1, complete 108-byte stdout and 584-byte stderr. The observed failure was the original 600-second gh download timeout. This is a transport failure and is not the cause of the original F64 failure. No original content was executed there. The read-only file-info query for its partial ZIP did not return a result, so no size or hash is assigned to that partial file.

The separate source deployment job `1a287d18d65-774e-478c` remains UNKNOWN after a same-ID job-directory FileNotFound response. No replacement deployment key or 3478 A/B cold launch is included here.

The hosted reader is an explicit whole-file inverse of the successful diagnostic run 50199693969 at commit 651afde21c5685f534ef4e443ff92a77af4d6297. Twelve recorded source edits change the fixed existing artifact identity, the selected original failure subtrees, and the independent diagnostic labels. The workflow changes only the diagnostic identity. All complete ZIP and TAR member hash, size, mode, CRC and EOF checks remain intact. The existing 900-second hosted download deadline, 30-minute workflow budget and 20-GiB post-download free-space floor are unchanged.

Fixed artifact: 17200865572, 3555682195 bytes, SHA256 d474aaeeb96413c8c4f0b83eb78ba96dfb0daa97c7ba00119ce77889d1b06815.

Fixed inner controller archive: complete-controller-reference-and-F64.tar.gz, 3076433000 bytes, SHA256 9b99699921e62a2f5cdfb74a5acad9515c432e92c711e1996a4e7e7ae5e346fb.

Fixed compressed original manifest SHA256: f149d1e2eb02eb9d89a3aa844b28e99db55382c18ab2c2d659e83a14b444a5fb.

The selected output includes the complete original strict-control subtree, the outer V5-stage process artifacts, root/F64 reports and the fixed f64_half_controls source. Every member of the complete original ZIP and selected inner TAR is read and verified before transport PASS is reported; selection does not replace that whole-archive validation.

Source-only checks passed 13 positive controls and 15 rejections. The checks parse the actual reader, verify both complete file inverses, exercise selected-path boundaries and reject changes to original download, storage, population and byte-validation gates. These are source controls, not execution of the failing workload.

A single push to evidence/joint50235158158-artifact-diagnostic-v1 triggers this read-only task. Its immutable run identity and actual terminal evidence will be recorded separately. The original failed numerical run and all original budgets/populations remain unchanged.
