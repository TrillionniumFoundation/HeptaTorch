# Complete original source257 results for the combined47 float8 diagnostic candidate

This directory preserves the complete original Complex32 **source** population for the candidate identified by source index `2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b` and native image `3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72`.

Both clients completed the unchanged 257-case population under the original 1200-second / 4-GiB aggregate native budget. The original 11,725-byte population controller, 13 original observation/Owner definitions, strict comparer, 128-case reference batch boundaries, and all capture/replay behavior were retained.

| Client | Cases matched | Native seconds | Batches / children | Capture frames / replay frames | Complete Owner reads | Checkpoints |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| canonical | 257 / 257 | 589.4516890340019 | 5 / 10 | 204928 / 204928 | 2580 | 1799 |
| matching | 257 / 257 | 953.0079027669854 | 5 / 10 | 256155 / 256155 | 2580 | 1799 |

## Independent complete readback

The pure file readback completed in 50.280490757955704 seconds under its original 60-CPU-second / 120-wall-second / 1-GiB bounds. It read and rechecked every indexed artifact, all original numerical observations, every request/response frame, every compressed Owner image, all eight live tables, all live descriptors and censuses, every case release, and all seven checkpoints per case. It recomputed the original strict comparison against the complete original reference population.

Each client's capture and replay bytes are equal. Cross-client numerical observation bytes are equal. **Cross-client wire equality is not asserted**: the matching client uses a different number of protocol frames.

The original reports and five other complete JSON files per client are losslessly preserved under `envelopes/`. The exact bytes were compressed directly; original JSON was never parsed and reserialized to make these envelopes. `pair-readback/FULL_OBSERVATION_COMPARISON.json` records the complete strict comparison. `DERIVED_OWNER_RELEASE_BINDINGS.json` preserves all 257 release records per client. The 3,250,019-byte complete input readback ledger has its own exact envelope.

Each envelope contains `compressed` and `uncompressed` byte counts and SHA-256 hashes. Decode `data_base64` as Base64, verify the compressed pin, inflate one complete zlib stream with no unused tail, and verify the full uncompressed pin. `controls/MAKE_EXACT_ZLIB_ENVELOPES.py` is the original unchanged 5,303-byte encoder and roundtrip verifier.

## Source and scope

The matching portable source package is [runtime/combined47_native_r47](../../../runtime/combined47_native_r47). From the repository root, `make r47-combined47-source` restores the exact 110 files and `make r47-combined47-native` invokes the original 64-unit / 65-child build workflow with all 14 limits and the 16-MiB image limit.

These records establish this candidate's two complete source257 numerical/Owner/replay runs. They do not transfer qualifications to the later page-cursor candidate, admit complete SOURCE, establish full3043 execution, or declare the full PyTorch rewrite complete. Original historical packages and previous failures are retained separately.
