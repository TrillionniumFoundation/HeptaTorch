# Root review: integrated math and targeted gradients, 1295 HIA functions

## What this increment establishes

The source aggregate is 4,278,959 bytes, SHA-256 aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78. It composes the frozen common 1233 source, the 1257 private-NaN math source, and the 1271 retained-intermediate targeted-gradient source through complete function bodies. There are 1295 internal HIA functions and 17077 blocks in 26 physical compiler units. These are implementation counts, not counts of implemented PyTorch APIs.

All 1224 common unchanged function bodies and all 1233 common ABIs/effects were compared in full. Five math and four targeted overrides, 24 unique math helpers and 38 unique targeted helpers were accounted for, including the three declaration-renamed delegation bodies. All three whole parent sources were reconstructed byte-for-byte by inverses. The new source passed the original parser, SSA checks and unchanged partition limits. Actual source-generation job: 1a266b1a8de-10ced-a831, exit 0.

The independent compiler job 1a266c1ceeb-10ced-a8fe exited 0 with all 26 new compiler objects. Original per-unit 120-second and overall 3600-second limits, ELF predicates and compiler checks were retained. The linker was not invoked for this aae68 aggregate; no native runtime or cold-build qualification is inferred from compiler success.

## Original 250-case model result included separately

Actual model job 1a266c1d396-10ced-a8ff completed with exit 0 and full durable stdout/stderr EOF. It evaluated all 250 original cases and 1000 rounds: 765 numerical rounds, 235 exception rounds, zero unsupported rounds and zero failures, with 24 semantic-error commits. The complete aggregate model report is included as root-model-original250-report.json, together with its original terminal and output authority. Report SHA-256 b7f4a7e37fd64345e1980ee58b14b163ff162c8af01211f2ad6aa8780b4618b5. This is a model execution against the unchanged existing reference; it is not a fresh Torch or native execution.

The five original fields is_view, base_is_none, is_leaf, storage_bytes, and physical_hex remain outside this model's observation coverage. The full per-frame model directory is not inside the source/compiler archive. The newly added aggregate result and actual terminal/output must not be mistaken for that complete model directory.

## Archive and publication verification

The frozen agent packet has 80 leaves: 79 full UTF-8 leaves and one archive blob. Its manifest is 4af116cfac53653864f359c2fcf9beece17ba021de957e8e6372bb278bc5795b; its original tree representation is d51308921104cefc39725f12754027d1b4b55423cd3e67315ccc555e4e36335d. Root received and independently verified every complete inline file by byte length, SHA-256, Git blob identity and mode. The archive is 1716612 bytes, SHA-256 c503106bf42a161410b8152fe09b849b5232311901d37a692c8e5443537c2f9b; all 39 transport chunks and actual Git blob 12a93d61239595e78966e56efa45b9e6da50691d are recorded in the actual immutable upload receipt.

The archive contains 262 original files (64029086 bytes), deduplicated as 167 complete CAS objects (33087098 bytes). It contains all three parent source aggregates, complete generation and compiler directories, 42 generation inputs, 122 compiler inputs, all 26 source/object pairs, and original compiler streams. It does not close the transitive historical canonical-800 proof corpus. The frozen pre-upload report correctly records upload false at package creation; subsequent original Git API receipts establish the actual immutable uploads. The large aggregate and inverse proof are represented by their verified actual Git blobs in the API request, without changing their frozen contents or manifest.

Root adds this review, the frozen manifest/report and actual packaging terminal/output, actual immutable upload receipts, and the separately completed model aggregate/terminal/output. After the ref update, ordinary Git must read back every full payload, file mode, resulting tree, unchanged sibling, parent commit, ref and unchanged shared worktree/index.

## Scope limits

No two-cold closure, complete Softmax/Softmin/LogSoftmax numerical qualification, fresh Torch oracle, OS-level rollback qualification, canonical-800 source seal, or complete PyTorch API implementation follows from this increment. Known native failures and subsequent candidate fixes remain separately evidenced descendants. The project-wide completion counters remain 0/2590 native declarations, 0/688 derivatives and 0/17 system contracts; default800 is unchanged.
