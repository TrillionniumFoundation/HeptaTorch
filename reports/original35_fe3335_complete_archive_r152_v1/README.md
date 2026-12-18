# Complete historical FE3335 archive

This directory preserves every byte of the existing historical FE report. All 37 bounded chunks came from the same pinned original file version. The missing chunks were recovered without rerunning the FE proof, a native runtime, or a Torch reference.

The independently executed archive reader exited 0 with complete stdout and empty stderr. It checked every raw chunk SHA-256, every complete text transport and immutable Git object identity, the complete gzip SHA-256, exactly one gzip member with a valid CRC/ISIZE trailer, complete EOF without trailing data, and the SHA-256 of all 59,171,203 original report bytes.

| Representation | Bytes | SHA-256 |
| --- | ---: | --- |
| Complete gzip | 2,361,135 | `ec8eb185b51c79ceda04d86c876104dd13322dd1a58d0d8588769a1f59270ff9` |
| Complete original report | 59,171,203 | `bffd4691a89e488c97c8ed2763ea0f41636d0fb8d1ad86c43faa9170c719ed0e` |

The raw report was streamed in blocks of at most 65,536 bytes. It was neither parsed as a full JSON object nor reserialized. This preserves its exact historical identity.

To reproduce transport verification, copy `verify.py`, `manifest.json`, `request.json` and the complete `parts/` directory into a fresh directory, then run `python3 -I -S -B verify.py`. The frozen request covers all 39 input files; the request itself was the 40th file in the complete local Git freeze. The reader creates a fresh `readback/` directory and rejects existing output. Its complete execution evidence and all input readbacks are retained here.

Two SSH transport reads closed unexpectedly, at offsets 786,432 and 2,031,616. Both original failures are preserved. Only each missing pinned chunk was read again; no historical proof or reference task was restarted.

This closes the historical archive transport gap. It does not grant source, numeric, family-domain or default-runtime qualification to a38, either 3,398-function successor, or any other image. Existing original33 and original35 qualification results remain unchanged.
