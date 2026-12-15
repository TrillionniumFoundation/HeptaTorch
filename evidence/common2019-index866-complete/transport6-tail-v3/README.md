# Index866 archive transport: unchanged prefix and smaller tail

The canonical archive remains exactly 230635760 bytes with SHA256 edeae772ba6092dbd7070e622757539ad3324d53612d233cd71a9f4a8092b219. Its complete 21091-member archive and original 21090 raw files are unchanged. No numerical or Owner qualification is rerun or weakened by this transport change.

The 13 already-published 12 MiB prefix files remain unchanged. The planned tail has ten 6 MiB parts and one final 4143344-byte part. All 24 selected parts were fully reread and compared byte-for-byte with the original archive before publication; the exact plan includes offsets, lengths, SHA256 and Git blob SHA1. It also preserves the original 60 metadata files without changes.

This commit publishes tail-000 and tail-001 only, derived from the exact original phase13 block after 274 individually verified transport chunks and whole decoded SHA256/Git SHA1 checks. The original 12 MiB connector request was rejected by the MCP 16 MiB request-body limit. Prior Git HTTP408 and desktop API HTTP400 failures, the original prepared commit e9cdb3b0b5f980f91c4f723eff5513ca83552217, and all unused earlier plans remain retained; the old failed prepared commit is not represented as published. Remaining tail and metadata publication is still pending. This is a partial transport checkpoint, not mainline suite closure.
