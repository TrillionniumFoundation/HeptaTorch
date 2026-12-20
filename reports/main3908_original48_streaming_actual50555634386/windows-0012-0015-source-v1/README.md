# Fixed1071 windows 12–15: SOURCE table only

This is a deterministic table from the complete unchanged original Plan and collection. It reuses the three complete official metadata responses already saved for W11. No new official API call, job-log read, payload read, codec call, GO/START or ref write is performed.

All four selected jobs are queued with zero steps and no matching window artifact in that exact saved snapshot:

| Window | Fixed job | New parts | New raw bytes | Whole-file finishes |
| --- | --- | --- | --- | --- |
| 12 | 155998394797 | 1034–1036 (3) | 2,025,000 | 0 |
| 13 | 155998395309 | 1037–1144 (108) | 15,024,155 | 91 |
| 14 | 155998394994 | 1145–1250 (106) | 12,728,994 | 92 |
| 15 | 155998394974 | 1251–1332 (82) | 18,250,358 | 60 |

The important carry distinction is explicit. W12 completes no file, so the unchanged executor requires no prior index for that window. Its three new parts must remain available alongside W11 parts1032–1033. W13 finally completes file843 and needs five prior indexes from two actual producers: W11 supplies1032–1033, W12 supplies1034–1036. W14 needs only1144 from W13. W15 requires no earlier part for its finishes.

The output records every planned whole-file finish, its exact original identity, complete part ordinals and original producer windows. It also separates new outgoing parts from all outstanding parts carried across multiple windows. All prior receipt pins, actual parent bindings, logs, STARTs and actual results remain null. No producer's queued state is presented as success.

Every original per-part, chunk, index and both-metadata window allowance is retained. Global original16MiB/64MiB failures and numerical HOLD remain unchanged. The conditional final inventory is 1,071 original files plus15 current proof files, 1,086 total files and1,333 parts. Their whole total is243,589,069 bytes, of which231,463,063 are original-file bytes. These are Plan obligations, not new byte receipts.

Replay by reading the whole prepare.js and input.json pins, evaluating the program, and calling:

    prepareMain3908W12To15SourceTable(input, readBlobRaw)

The function only admits its exact SOURCE/metadata whitelist. The complete output must equal source-table.json byte-for-byte. Fresh replay read14 complete objects totaling2,409,300 bytes, passed369 source checks, and reproduced the entire183,276-byte table. The original host loader, Window, Plan admission and CollectionJoin are not executed by this table.

Actual W11 has not been claimed by this package. Each later window still requires its own updated official terminal metadata, exact saved parent indexes, separately reviewed SOURCE input, and Root's unique GO/START before any actual operation.
