# F32 nonleaf 3351: actual independent local paired cold build

The exact 3335 parent was rebuilt through the unchanged 3348 producer and the new 3351 producer. All five phases completed with exit 0, full stdout/stderr EOF, and zero stderr. Both native builds used the fixed original compiler/linker, no reused objects, 29 units, and identical complete inventories of 94 products.

Source: 10970693 bytes, SHA256 `8677fb3bd0043aabaa9f3aff6a8ce15f374ff91166ac1cedaefa7d3c884f2053`.
Native: 12386304 bytes, SHA256 `36e906394bc9a769fc27f0d5832f23ed6ddf17113f0c34c251a6362c6cbcfe9c`.

The only change relative to 3348 is the exact independently generated Q60 tanh delta: one whole replacement of `ranknf32nonleafmath_forward_word` and three new integer helpers. The full inverse restores every byte of 3348. All graph, allocator, VJP, Saved/Version, Owner and 57/58 protocol bodies remain unchanged. The 17-file source producer was already published at `3ef5c1cd5b8d1990d8a4221a5d25180c9daea496`.

The five child stdout streams here were recovered verbatim from the fully read parent controller mirror and independently checked against each authoritative embedded child terminal's complete byte count and SHA256. Zero-byte stderr streams also match their terminal pins. `embedded-terminal.json` is the full terminal value embedded in the paired report; the original separate child terminal file has not been independently transported. The full paired report, source admission, inverse, and both build reports were read in full before the local environment went offline. Native product files remain in the original local execution directory and have not yet been archived outside that environment.

The unchanged 31-file native observer and original 16 literal cases were then launched against this exact image under local session `47317`, after exact request Git journal `272015c0582dbe2c64d1cd02afff0cd63c76e850`. The environment went offline before its terminal and raw observations could be read. Its result remains UNKNOWN; no replacement launch or numerical success is claimed. The independent 3351 strict comparison has not been started. The 3348 tanh numerical failures remain preserved in their original report.

This increment establishes source and paired native build admission only. It does not grant 3351 tensor numerical, lifecycle, broader F32, or full-PyTorch qualification.
