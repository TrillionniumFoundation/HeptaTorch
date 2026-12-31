# Original local native build: verified prefix recovery

The original capsule was 16,695,296 bytes; exactly 108 of its 170 transport parts had reached Git before executor disconnection. This package uses those 108 immutable originals only. It starts no local or H process and does not repeat any native build.

The full 116,250-byte MANIFEST.json was recovered and matched SHA256 341d28ba0a6b91af2ff18d164704c2140230866cedc96717bebc08bb108c0d32. All original 334 paths and 188 unique contents were inventoried. The complete compressed prefix is 10,616,832 bytes / fef6594bd2a673796bb7ff28ab58a1af4b4972897d016f64ec7989d1f4b2ae14. The actual pure-V8 audit took 123,225 ms and decoded 60,345,707 prefix bytes. No CPU, AS, or aggregate-cgroup execution limit is claimed for V8.

Exactly 113 complete tar objects (59,671,587 bytes, 168 original paths) were fully SHA256-verified against the original manifest. Their complete bytes remain carried by the original 108 Git parts, with the exact independent reader and complete member offsets provided here. Thirty small original bodies are additionally stored directly and whole-read from Git. The report maps all 113 recovered and all 75 unrecovered objects. The 75 unrecovered objects total 32,767,336 bytes. The final partially decoded a0da5155... member is not published as a complete original.

Priority original bodies recovered directly:

- actual-v2/REPORT.json: 5,772 bytes / 0b02c1acc9c14d14bec1b4c1842c97df3300c1eca84f2efd14e8850aa9915d14.
- actual-v2/build/CURRENT110_ENTRY.json: 30,215 bytes / 7e6b7b8f0dbc7609fd361ffc4cae404a795c3d35960a2c016eb21ce36739dcce.
- INPUT_SNAPSHOTS.json: 1,081 bytes / 67d7c82f0477c9b441d5562f7fae510a61aa105bb6af56e1c5e75d17c557ea05.
- actual-v1/REPORT.json: 5,166 bytes / 7ea52f76bde4c84bdbd0d2f70fe296f5444b0cf39aec2422d868a2cb14295d0e.

The complete 20,700,500-byte actual-v2/build/link.request.bin is also verified and carried by the original prefix: SHA256 9f0969e952e8e3f5f0b762359149eb5b3c304ed28122decc0979ff8b7b722e5f, tar body offset 38,866,944, padded end 59,567,616. It has not been rerun or replaced.

build/build.json, the original LAUNCH/REQUEST records, and the native image are outside the recovered complete-member set. The original ledger retains the actual build/pack terminal and summary responses; exact JSON object slices from that ledger are included as extracts. Those extracts are identified as ledger content, not newly observed process responses.

The DEFLATE stream and gzip trailer are incomplete: full CRC32, ISIZE, stream EOF, tar EOF, and complete archive custody are false. The recovered source/model bytes do not grant aggregate-cgroup, supervised65, machine64, SOURCE, or runtime qualification. Historical physical entities remain historical; any later materialization creates new entities.

The reader passed complete stored/fixed/dynamic DEFLATE crosschecks with the original strict zlib reader, every byte of 265 gzip prefixes, every byte of 3,072 tar prefixes, and 18 negative controls. The initial stored-byte truncation bug, its actual counterexample, and the exact complete v1-to-v2 inverse are retained. The correction advances output length only after a stored byte has been read successfully.
