# MOV32 compiler: actual complete 88f4 runtime65

The new compiler completed one new local original65 build in session 46370. All 64 compiler invocations and the final linker invocation succeeded, with both streams complete. The actual elapsed time was 87.79352827799448 seconds. The original 600-second whole-build bound, 120-second tool bound, 4 GiB per-child address-space limit, and all 14 compiler/linker/stack caps remain unchanged. This local component does not establish an aggregate cgroup gate.

The complete new image is 16,441,344 bytes with SHA256 dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760. Compared with the original 88f4 image of 16,769,024 bytes, the measured reduction is 327,680 bytes. The unchanged 16,777,216-byte image limit now has 335,872 bytes available. This is a full executable measurement, not a source instruction estimate.

All 4,540 HIA runtime functions, all 64 source units, all client files and the stack inspector remain byte-identical. The new 113-file package changes exactly two file bodies: PROFILE.json and tools/current_runtime/build.py. The PROFILE changes only toolchain.compiler and builder.sha256. The builder changes only its unique COMPILER identity literal, from the original b1c851 producer to the measured fba16d producer. The complete old/new PROFILE and builder bodies and forward/reverse relation are retained. The new PROFILE is 107,174 bytes /49cf760a608045baf84f4b1550619c9d537a9b3145dda75cd063a55b9bde0da9. The new builder is 18,797 bytes /6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251.

The preparation actually copied and re-read all 113 members, then executed the original complete source checker. It passed in 3.80425 CPU seconds and 4.314425586 wall seconds under its separate 60 CPU /90 wall /2 GiB source-only budget. The old 88f4 package and old native outputs were not modified or rebuilt.

The complete native capsule has 82 immutable parts. Its 16,024,631-byte ZIP contains all 204 original output files, both full controller/inverse files and one manifest: 207 members, 91,440,497 decoded bytes. The full image, all 64 objects, all 64 exact compiler input texts, the complete ordered link request, both actual tool snapshots, build.json, original native report and complete builder streams are preserved.

Capture passed with 47.200408 CPU seconds and 47.575608714 wall seconds. The independent reader passed with 3.439274 CPU seconds and 3.475406632 wall seconds. Both retained 60 CPU /90 wall /512 MiB. The reader verifies every immutable part, every ZIP member CRC/SHA/single-DEFLATE EOF, every source/object/process join, the exact 64-object link request, and the full new image and tools. It executes no compiler, linker or runtime image.

The earlier complete compiler producer remains separately preserved by ledger 961456d5a9cb925662f612bf3d70cf47c3126fe1. That original 17-process bootstrap was not rerun.

Independent instruction/CFG/relocation equivalence is being handled separately by precision_continuation. This capsule does not claim that semantic proof, new numerical/application acceptance, aggregate cgroup qualification, or full SOURCE admission. The formal GitHub Actions source/toolchain/original65/machine path is also a separate explicit new identity. Historical jobs remain unchanged.

Root is the sole main-branch writer. Every payload in this ledger has been created in Git and completely read back.
