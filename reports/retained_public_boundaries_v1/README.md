# Exact 2504 retained public boundaries

The fixed 16-case gate completed on source `f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b` and ELF `f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386`. The native process, complete raw replay and final qualification process each exited 0, reached both stream EOFs and emitted no stderr. This is the existing 2504 image with retained opcode 60018 and layout opcode 60017. It does not qualify the proposed unified 60024 image.

The population consists of eight held-public-gradient cases, four private-intermediate lifetime cases and four public-protocol cases. There are **48 backward calls compared with the unchanged complete actual Torch reference** and **16 native-only backward calls used for private intermediate lifetime controls**. These are separate populations, not 64 Torch comparisons. All 16 cases reclaimed all Owners.

The four public-protocol cases each exercise 37 fixed invalid requests twice: once alone and once after an actual prefix that clears two existing nonnull gradients. All 296 refusals returned the exact original status (200 status-1 and 96 status-7 responses), no replies and unchanged complete Owner bytes and mappings. Twelve successful readonly queries also preserved the whole Owner state. Public zero/stale handles, malformed headers, geometry requests and shared Version behavior do not constitute injected corruption of an internal Row or stored Version record. That separate diagnostic scope remains open.

The complete native run contains 856 frames, 1,892 Owner observations and 488 rollback frames. Independent raw replay read all 723 native files (13,885,300 physical bytes) and reconstructed all 1,322,553,408 logical Owner bytes. The final qualification re-read those originals, the 27 pure-output files, every bound source/reference file and the exact-image build records. The complete build proof contains 378 files, nine reports, 290 products, 94 native processes and four coordinator processes. No original HIA, numerical comparator, frozen case or actual Torch reference was changed for this gate.

## Complete original reports

`local-qualification.json`, `result-producer.py`, the three process records, `final-build.json` and `source-manifest.json` are the exact original bytes. The native and pure report envelopes each preserve their entire original JSON, including all observations, source and build bindings, per-case records and inventories. They are compressed for repository storage; no fields are removed. `originals-manifest.json` binds every original and representation. In total these nine originals contain 13,203,909 bytes.

From this directory, reconstruct every original and verify all report joins with:

```sh
python3 -I -S -B read-originals.py --restore /new/empty/originals --output /new/report-readback.json
```

The reader validates strict base64, one complete gzip member, its CRC and EOF, each fixed original byte count and SHA-256, the complete native/pure observations, separate mathematical and lifetime counts, every original process terminal record, the complete source/reference/build joins and the original file inventories. `report-readback.json` records an actual successful execution of this reader. Restoring reports does not itself execute HIA or re-read the external Owner blocks; the original native, pure and qualification processes establish those facts.

`make-publication.py` reproduces this lossless publication from the nine fixed original byte strings. `result-producer.py` is the original independently executed full-raw qualification producer. Complete raw native and pure files remain at `/data/heptatorch-26f138-native-retained-public-boundaries2504-v1/{native-v1,pure-v1}`; this repository report set does not claim those raw blocks are embedded here or already saved to a new Library object.
