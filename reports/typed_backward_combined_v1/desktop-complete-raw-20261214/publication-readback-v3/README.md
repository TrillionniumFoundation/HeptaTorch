# Actual exact-commit GitHub archive readback

H job `1a278bbf953-10ced-1cc0f` completed with authoritative exit 0, 599 complete durable stdout bytes, empty stderr, no timeout and no automatic supervisor retry. It refetched the manifest, helper and every archive byte from fixed commit `529a10dd49175e286e8d08b01a5d3ddae76751bb`.

All 32 bounded HTTP ranges were received completely. Two unsuccessful transport attempts are retained in the history and as their exact saved partial files: one timeout with a zero-byte saved partial, and one incomplete read with 360,448 saved bytes (SHA-256 `fe6a06ac0badd3ea66d6e3b083e47043dddfbdef88164f121eb79152ab7b553f`). The failed partial was transferred with all six independent chunk hashes and its complete SHA-256 rechecked before committing its exact Git blob `f271bf1a81c1cc6f7301ca1ac56504667e7b9f45`.

The script reassembled all three complete fragments and checked their whole SHA-256 and Git object identities. It then actually executed the downloaded unchanged `reassemble.py`, required exit 0 and empty stderr, and compared its entire output with the original desktop archive byte for byte. The complete compressed archive is 16,402,412 bytes, SHA-256 `da35b1d5e6ae05f692924be149757add60d0a986cf88cf0d946d6541160142d6`, Git object `e5e2717dae974f9447084a4512d247cd0a066ecb`.

The exact report is 4,427 bytes, SHA-256 `de6960f3a51bb4be19f5839bf6fc0cc9019e49e4c575e11e2498d56709679d84`. All 32 range receipts are 37,411 bytes, SHA-256 `6489eb6b7f6e871ce2745a99ded23680cc9e35e0e2b0215a75bbf9865786d116`.

This closes archive publication/readback. It does not rerun the runtime or upgrade the incomplete desktop five-entry matrix. The complete original136 and mixed6 desktop gates and partial combined216 gate remain exactly as retained. The earlier v1 unknown launch and v2 failed full-fragment download remain in `../publication-attempts` with their original outcomes.
