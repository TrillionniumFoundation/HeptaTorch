# Common SOURCE131 exact four-report artifact reader

This is a new independently bounded session for the four reports that were INDEX_ONLY in the successful common SOURCE131 job. The candidate author has not downloaded this archive or read its four production report bodies. Historical SOURCE126 failure and all previous archive/log budgets remain unchanged and closed.

## Fixed source

- Run `51461413252`, job `159027447312`, attempt `1`, source commit `cbec57d0287d00f37d050d438f753f8165a88914`.
- Artifact `17715734938`, name `logical-tracked-common-source-51461413252-1`.
- Complete ZIP: `3580346` bytes; SHA-256 `7b498385a6b5f7889803db641d99863d4005df6e9d0b233e300e15d461901752`.
- New session `logical-tracked-common131-artifact17715734938-independent-v1`; root budget ledger `R135`, planned and unspent at author seal.

| Role | Exact archive member | Bytes | Parts |
| --- | --- | ---: | ---: |
| common | `controls/source-report.json` | 1370140 | 4 |
| logical | `logical-controls/source-report.json` | 2600070 | 7 |
| tracked | `logical-controls/tracked-owner-source/source-report.json` | 1563713 | 4 |
| readmission | `controls/complete-source-readmission.json` | 5540446 | 14 |

The four reports total 11,074,369 bytes. Logical and readmission exceed the old 2 MiB single-member ceiling. They use exact separate size caps. All original JSON, whitespace, integer lexemes and schema remain unchanged in 29 UTF-8-safe parts, each at most 400,000 bytes.

## Preserved implementation and boundaries

Of 33 original top-level definitions, 25 are whole-byte unchanged, including the complete SOURCE18 function, physical whole-file reader, exclusive fsync writer, safe storage request, bounded response readers, immutable POST/complete-GET verifier, UTF-8 splitter, manifest framing and main entry point. The eight changes bind the new fixed request, endpoint, four-member admission, part plan, expanded SOURCE22 and capture metadata.

Exactly one artifact API GET and one approved HTTPS storage GET are permitted. The full ZIP identity must match. Every member header is checked, and only four exact members may be inflated. ZIP_STORED and ZIP_DEFLATED remain supported. The original SOURCE131 upload step omits explicit compression-level; the exact archive size and digest come from its complete retained terminal. The large offline positive fixture explicitly uses DEFLATED to stay within the smaller 3,580,346-byte ZIP limit.

The unchanged bounds are 8192 entries, 4096-byte member names, 800000-byte blob API replies, 2 MiB rendered console, 65536-byte reserve, 30-second socket timeout, 240-second capture timeout and 30-second kill-after. No retry is permitted. This new session alone permits 29 immutable blob POSTs and 29 complete GETs. No refs, trees or commits are written. Credentials appear only in capture after actual SOURCE40 succeeds; checkout does not persist them.

## Completed author validation

- Five complete forward/inverse routes reproduce request, program, workflow, decoder and hosted controls: 89 literal replacements.
- The executable construction verifier passed 654 predicates / 78 labels and read 52 complete pinned files totaling 3,148,178 bytes.
- All 26 hosted JavaScript controls passed. Their positive path made 29 local fixture reads and reconstructed all four original-size synthetic bodies, totaling 11,074,369 bytes.
- Eight new hosted groups contain 38 refusals covering each report's omission, member duplication, three identities, tail part, tail GET, counters, retry and role order.
- Original retained terminal: four complete Git parts joined to 1,289,572 bytes with all three identities verified. Four raw INDEX packets and eight unsafe timestamp lexemes remain exact original strings.
- Baseline `64f2b57721ed82714ddcaa840dcd41866fbc8c08`, tree `d44a133d96bc81868b91bb026bdfb94ef0238302`: 42 retained blob paths match; 14 new candidate paths and 29 future original-part paths are absent.

Actual CPython SOURCE40, archive access and production report reconstruction have not been executed by the author. CI must execute the unchanged original eighteen controls plus the adapted twenty-two. The adapted CRC, UTF-8, duplicate and suffix cases cover all four members; identity refusals cover each member's blob SHA, length and SHA-256. All 29 POST/GET pairs execute only through offline fake HTTP during SOURCE.

## Reproduction and next step

`verifyCommon131ReaderConstruction(H, F, inputPin, inputRaw)` reads `review-inputs.json` and its complete bound sources, with `F[path] = {pin, raw}`. It replays the full routes and all hosted controls and reproduces the saved construction review. It makes no network requests.

Root publishes all thirteen payloads and READY together, arms only the new R135 session, and retains all older closed budgets. The new workflow is `.github/workflows/hia-logical-tracked-common131-fixed-artifact-reader.yml`; the exact new request path is its push trigger, with run_attempt 1 required.

After actual SOURCE40 and that single session finish, root retains the new reader terminal once. `decodeCommon131ArtifactManifest(terminal, H, request)` validates the complete manifest and embedded SOURCE18/SOURCE40 raw reports. `readCommon131OriginalReports(decoded, H, IO, request)` reads all 29 fixed parts and checks all four complete original identities. Semantic admission follows complete reconstruction. An INDEX packet or manifest alone does not qualify a report.

No native, numerical or full PyTorch qualification is granted.
