# Actual 2962 dual-overlap168 source preparation

The actual source-only job `1a287a76b16-774e-45bc` succeeded with exit 0, 130 stdout bytes, no stderr, complete durable output, and both EOFs. Its original report is 7,114 bytes with SHA256 `0a7891f441903094d114fc5c6ffe1c61daadc51b32fd53f2f733d915506a90c1`.

All nine actual source inputs are retained under `source/`, including the original 84-case fixture and wrapper, the three fixed protocol/Owner modules, the complete original special4 observer, the new 168-case fixture and wrapper, and the full fixed 168-case reference gzip. `source-manifest.json` is the original physical producer's complete nine-file SHA256/mode manifest.

The new fixture is 28,261 bytes / `a55677d1c4f6b55d28a30f39516d6a7ad8a1b597b63ad212098e86b48eee3f11`. The wrapper is 4,855 bytes / `e45336664d6b31c222ee2a8ece91bfed074c62af31e5c81a4dceb5dd923468f9`. The complete 24 fixture edits and 9 wrapper edits reproduce both actual new files and invert to both complete original files. The original source predicates, tensor checks, protocol, Owner handling, 3,600-second native child deadline, and 20 GiB free-space floor remain in the source.

The original fixed-reference gzip is 341,573 bytes and expands to all 15,444,805 original bytes, SHA256 `8c4292ab0750097fa152a22f6878458d685052451c0ba8ecb99832ebcd9c3545`. The full source-check gzip is 377,177 bytes and expands to all 16,999,647 original bytes, SHA256 `f809b6aef4a702241dbcd08ee2dbf99421591fcefbca1f369220965047e0d9eb`. Both were independently decompressed with exact gzip CRC32/EOF checks, hashed over every byte, and fully parsed. Both contain the complete 168-case/504-backward population. The source check did not execute HIA or Torch.

The complete actual 8,511-byte `executed.py`, 8,640-byte stdin payload, source derivation, child terminal, empty child streams, outer terminal and complete outer streams are included. The original outer launch response was not independently fetched. `source-request-derived.json` is explicitly a reconstruction from the two original files and the parent agent's recorded resource parameters/digest; it is not presented as an original launch receipt.

One failed SSH read is retained. The later bounded reads use the exact file-version token for every gzip chunk and preserve full chunk hashes. Publication collection and replay execute neither native numerical code nor Torch. This source preparation grants no numerical qualification. The separately launched numerical job remains under the root agent's ownership and its outcome is not claimed here.
