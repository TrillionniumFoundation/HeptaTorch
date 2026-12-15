# Complete numeric485 publication proof

`proof.json.gz` preserves 107 complete files: the prepared and successful publisher reports, complete manifest, actual H request/launch/terminal authority, and all 96 raw Git stdout/stderr files. Every captured record contains full base64 bytes, byte count and SHA-256. The producer actually checked all 18 published source files and their complete Git blob identities, consumed every stream, and verified that the original shared 941 checkout and index remained unchanged.

The compressed 36,763 bytes have SHA-256 `0e9e5eba7fd83f6441c19f3b680d18ce111375c6372850087e268742f8081230` and Git blob `f963672f3f2895aae996990ae2bd6ec3cb3d9e90`. `receipt.json` also binds the complete uncompressed JSON. Use Python `gzip.decompress`, `json.loads`, and `base64.b64decode(..., validate=True)` to inspect any `captured_files` entry, checking its full length and SHA-256.

`pack_publication.py` is the exact executed source. Its actual H authority and complete stdout/stderr are retained in the adjacent `h-*.json` files. This packer verifies evidence transport; it does not execute or infer numerical qualification.
