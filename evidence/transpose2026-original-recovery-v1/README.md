# Original transpose2026 failure: complete recovery

Transport run 49425085344 / job 152135221896 succeeded at cd027af9abba6b4ea674db8944231bdf6050a65e. master.json lists 35 actual UTF8 parts, linked under parts/, reconstructing 13 files and 24,817,478 bytes, including the full 14,338,973-byte diagnostic log and all 1,284 protocol frames.

The original comparison remains failed: 480 differences, split equally between physical_hex and logical_hex, affect ten nonempty Bool recipes and both release orders. All reference bytes equal native bytes after zero-to-00 and nonzero-to-01 mapping. Empty Bool cases 37 and 49 have no mismatch; no Version, geometry or public relationship differences were reported. The next HIA repair follows these actual results; no new product pass is claimed.

receiver-fix.json retains the first actual failure and complete one-edit inverse. Only the already-verified kind frame label is projected out of receipts. The new 8,677-byte receiver and unchanged original 11,562-byte receiver reconstruct every file exactly. actual-replay.json, peer-review.json and semantic-result.json retain independent full replay and the 144-row, 9,936-snapshot, 168,912-field reference relationship checks.

The original 144 native child observation bodies were not decoded again; their identities remain in comparison.json. The 1.22 GB product ZIP was not downloaded again. Original 2026 and 2044 failures stay unchanged.

Reproduce by verifying each actual part's size/SHA256/Git identity, concatenating exact bytes in master.json order, and running receiver.js with helpers.json's binary/canonical helpers and original-receiver.js; semantic-checker.js checks reference/comparison relationships. No new product, H task or workflow rerun occurs here.
