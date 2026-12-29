# Complete canonical15 client-input proof transport

All **122 original pages** and all **six original base64 envelopes** are now fully recovered and byte-verified. The envelopes reconstruct exactly **5,612,635 compressed bytes**, SHA-256 `7deda129bf234f630daced588cf660b411c15a50fe3f53d911867e074e1f8e78`. Complete bounded zlib decoding yields **54,294,230 original bytes**, SHA-256 `17a9193b6bbb525d27c78ca09fd1aa87ca179abc8d8348eba3c93341916a5c6e`.

Every original envelope's byte length and SHA-256 match the historical transport inventory, including offsets, part identities and original compressed/decoded identities. The full root review retains all 122 page records and the six immutable Git envelope identities.

## Full decoded validation

Root verifies the SHA-256 of the complete decoded payload and scans every byte with a bounded JSON/UTF-8 validator. The original document contains 21,757 objects, 7,290 arrays, 121,457 strings, 148 numbers and 5,429 literals, with maximum depth 9. No duplicate object keys or malformed UTF-8/JSON are found. The largest encoded string is 1,934,702 bytes. Original integer text is never reserialized; the large object tree is not materialized.

The exact validator and its decoder dependencies are retained with their 5 valid, 12 malformed JSON and 3 invalid UTF-8 controls plus the complete 117,789-byte real-report check. This closes complete transport and decoding of this historical proof. It does not rerun its semantic relations, original client population, SOURCE or native execution, and transfers no qualification to a successor image.
