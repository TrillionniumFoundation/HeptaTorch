# D7 source composition: ConstantLR, broadcast F32 sum, mean gradient version

The exact b7 complete113 is the parent. This composition applies the complete mean body patch `24ebd4e19ee4fe7cc8cb5df2551fba88a305bbae` and the complete broadcast-sum patch `e7068bdd220408a5849da9117fa937ed361b2cc0`. The ConstantLR, RReLU, parent-gradient and previous sum changes already in b7 are preserved.

Two old complete bodies change: `expm1_previous_incoming_describe` in unit02 and `reduce` in unit19. Three private broadcast-reduction helpers are added to unit19. Every other old body is unchanged. All original function signatures, 62 other units, the compiler/linker/inspector inputs and all 14 resource/source limits are unchanged. Unit19 appends only the three new exports; no external declaration is added. The runtime, two units, source manifest and PROFILE are the five changed members of the complete113; the remaining 108 members are byte-identical. ENTRY changes only its exact PROFILE binding.

## Actual complete source gate

The new execution 36589 passed the original 10 CPU-second / 15 worker-second / 20 outer-second / 256 MiB gate. Child CPU was 6.341773 seconds, wall time 6.348823651 seconds and max RSS 166,656 KiB. Exit was 0; both real pipes reached EOF, stderr was empty and the process group was absent. The controller fully checked the parent113, applied both patches with complete inverses, wrote and read back all new113, then loaded the new ENTRY and passed the original complete64 source-envelope/ABI/import/export/DAG gate. It re-read all parent and candidate inputs after checking.

Final source identity:

- Runtime: 16,237,479 bytes / SHA256 `240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7`.
- PROFILE: 86,249 bytes / SHA256 `c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314`.
- ENTRY: 11,421 bytes / SHA256 `5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f`.
- Population: 4,671 functions, 45,335 blocks, 215,204 instructions, 64 units.
- Complete imported-call instruction census: 27,476. Its separate read-only 10/15/256 check took 0.974236442 CPU seconds and 0.981976895 wall seconds.

The preparation controller is an exact 19-edit derivation of the frozen complete broadcast preparer `042f45aab3f0d3acd65a8a697735a6a263fd52e9`. Its original resource limits and checks remain. `COMPLETE_CONTROLLER_RELATION.json` preserves both full controller texts and the reversible edit list. The full 2,231,038-byte source/profile/ENTRY relation is carried losslessly in the source capsule and in `capsule/COMPLETE_SOURCE_RELATION.zlib.json`.

## Complete source and client custody

Capture execution 75434 and independent restore execution 2274 both passed. The complete ZIP is 6,532,160 bytes, SHA256 `a89153a54a5d5286a81c30920f97a9392c786de2f5b4edc08f30af718ccde883`. Its 146 members expand to 37,832,932 bytes and include all113 source files, ENTRY, all16 client files, the full source relation, both original patches and the source/census controls and records. All17 transport parts have been created in Git and completely read back.

The independent reader verifies the fixed full INDEX, ordered contiguous parts, whole ZIP identity, local/central/EOF consistency, every raw-DEFLATE EOF, CRC, SHA256, Git blob identity, mode and complete output readback. It does not run source, native, Torch or the client. Restored entities have new physical identities; no historical inode or timestamp identity is inherited.

The included client16 is the already frozen ConstantLR-on-D5 client, unchanged in this composition. Its manifest is 3,088 bytes / SHA256 `b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d`. It preserves the unified RReLU/Cat/Stack interfaces and all earlier optimizer/scheduler bodies. A new application run on this new source/image/client combination is still required; the source capsule does not transfer previous application qualification.

To restore all source and client files from the installed transport directory:

```sh
python3 RESTORE_COMPLETE_SOURCE.v1.py --frozen capsule --output /absolute/new/directory
```

The exact package is then `restored/package`, ENTRY is `restored/ENTRY.py`, and the client is `restored/client/heptatorch`. Both the original construction and the independent restore are immutable inputs to subsequent work.

## Qualification boundaries

No compiler, linker, HIA source VM, new Torch reference or public application was executed by this source delivery. Root separately owns the new native65/MACHINE identity. This source result does not confer native, numerical, cgroup, whole Owner, full SOURCE or full PyTorch qualification. The original mean case31 and broadcast-sum case30 failures remain unchanged and their fixed references are not altered. No main/ref, default or registry was written by this agent.
