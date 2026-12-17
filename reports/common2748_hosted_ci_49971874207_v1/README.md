# Independent common2748 hosted CI — run 49971874207

GitHub Actions run [49971874207](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49971874207), job 154031861356, completed successfully at source commit `1009a90f5694c6ae9fcad8661a4d4ac6e712b978`. Its exact original artifact was downloaded, streamed in full, and saved in Library. This directory contains exact selected reports and a separately identified local artifact reader.

## Retained original artifact

- Artifact ID: `17081368319`.
- Original file: `HeptaTorch_Typed2748_CompleteCI_49971874207_Original.zip`.
- ZIP identity: 20,201,531 bytes; SHA-256 `2a915d7a2355c2aa967102781dab3738ad23c0c54b099dc009335258d50c1e65`.
- Library file ID: `libfile_fde3_f-98fc4fece1f08191922687cea4768956_8da960a3c0b48191a74898256d846263`, version 0.
- All 1,308 ZIP members were streamed to EOF, with CRC-32 and SHA-256 computed for every member. Total uncompressed member bytes: 109,743,993. No complete directory expansion was performed.
- `complete-zip-members.jsonl.gz` lists every original ZIP member, its size, compression size, CRC and SHA-256. `library-save-receipt.json` and `library-save-verification.json` record the successful original-ZIP save and verified local identity metadata.

## Actual hosted results

| Original gate | Observed result |
| --- | --- |
| Full original workflow | All 21 stages exit 0, both streams reach EOF, empty stderr, no forced cleanup |
| Original cold predecessors | 2671, 2678, 2699 and 2711 built in this run |
| Combined common2748 cold build | 2,748 functions; 52 units and 53 actual compiler/linker processes; no object reuse |
| Historical normal4 full restore and pure replay | 2,293 files / 505,889,723 bytes restored; 4 cases, 56 frames, 64 Owner witnesses, 44,737,536 logical Owner bytes replayed |
| Original normal4 on both ELFs | 4 sessions and 56 frames per image, 64 original Owner witnesses, 8 native processes, 75,144,960 complete live Owner bytes compared |
| Fresh pinned Torch F32 reference | 8 cases, 40 calls, 8 clones and 32 backwards; Torch 2.15.0+cpu at git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e |
| Original common2711 F32 native gate | 8 cases, 16 sessions, 240 frames, 320 Owner observations, 32 backwards and 8 retained-overlap refusals |
| Original F32 pure replay | 16 sessions, 240 frames, 320 Owner observations and 223,687,680 logical Owner bytes |
| Original F32 on both ELFs | 16 sessions and 240 frames per image, 320 original Owner witnesses, 32 native processes, 322,948,608 complete live Owner bytes compared |

The combined source is 9,020,423 bytes with SHA-256 `8b3ec3da3d283bb2c345883bef008b672e46deaec6b27680088067080399105e`. The actual combined ELF is 10,432,512 bytes with SHA-256 `1a34376f2de7ee4e82b014f92ee5102e96499d8b79ecd3b496023f5b9f5cfae3`.

The original ZIP retains the complete combined source, all 52 partition and compiler input units, all 52 object outputs, the complete link request, the compiler and linker images, and the final ELF. The local reader joins these physical bytes to every original compiler/linker receipt. It also joins every stage request, original terminal and stdout/stderr; all 20 differential session reports and 296 frame rows; the untouched complete parent admission before/after; and the pure replay to the exact native report SHA.

## Exact reports and reproducible inspection

Files below `actual/` are copied byte for byte from the original ZIP. Their complete original member identities are listed in `artifact-readback.json`. The 1,044,192-byte original F32 native report and the full raw evidence remain in the Library ZIP; they are not duplicated in this small Git record.

Run the reader with only the Python standard library:

```sh
python3 -I -S -B verify_artifact.py --archive HeptaTorch_Typed2748_CompleteCI_49971874207_Original.zip --output artifact-readback.json
```

This exact reader was executed successfully against the saved ZIP. It validates archival evidence and report joins; it does not reexecute the compiler, native tensor tests or Torch. It streams members without expanding the large restored historical tree.

The historical normal4 full restored tree is not included in this uploaded artifact. The original normal4 runner's exact stdout and successful child terminal preserve its full restore and replay result. The failed local normal4 restore from a different run remains a separate failure record and is not relabeled by this hosted success.

This gate is bounded to the original normal4 and F32 overlap matrices. It does not qualify all dtypes, shapes, operators or devices, nor does it transfer numerical qualification to later images. The fresh reference retains its original `full_wheel_and_installation_custody: false` field. `full_pytorch_rewrite_complete` remains false.

