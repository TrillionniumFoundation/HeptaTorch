# Original fixed1071 window 4 actual receipt

The one authorized invocation was `g4:368`, after Root GO publication `ef20cc9ab7e1d0a05ccb881dd2601b669a52c2d2`. The unchanged loader and executor returned `PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY`. The actual wrapper was called once. Failure is null.

## Complete byte reception

All 14 new original parts, ordinals 854 through 867, were fully decoded, checked, published as canonical base64 Git blobs and read back. Their raw bytes total 7,907,732. The saved W3 part 853 was read once to finish file 814. Files 814, 815 and 816 are now complete, totaling 4,532,732 bytes. File 817 remains incomplete: only its six W4 parts 862 through 867 are saved; all 20 parts 862 through 881 are required for completion. No whole-file receipt for 817 was fabricated.

The exact byte equation is 4,532,732 = 7,907,732 + 675,000 - 4,050,000. W4 includes no new case-priority files. The six outgoing complete part-index documents are explicitly linked in ready.json.

The actual window accounts for 3,056,632 encoded characters and 7,990,264 raw bytes including the complete index and delivery proof, six file references, and 195 chunks. These remain within the original 4 MiB encoded, 64 MiB raw and 256-reference limits. The original global 16 MiB failure is preserved.

## Evidence and replay

The package preserves the complete START, input, bundle, outer, terminal, original window, delivery proof, original index and 49-event payload IO log. Those events comprise 15 complete reads and 34 publications, all with entire remote readback; none was a reused publication. IO and terminal closing publications occur after the payload IO capture. All 36 bounded publication states were captured as locator-only after full readback.

The closing ledger is an exact 41-edit source derivation from the published W3 ledger, with full before/after text and two complete inverse reconstructions. Its metadata-only review passed 274 checks. A fresh replay read 27 complete metadata/source blobs and reproduced the entire result byte for byte; its 31 replay checks do not repeat any original decoder or payload read.

Use the replay entry in ready.json. Do not call the actual wrapper again. Publication retains all 14 actual base64 payload blobs and all 14 complete part indexes. The source ledger only reads metadata; it does not reinterpret original binary or JSON body files.

## Scope

This is a byte-reception result. It does not qualify all 1,071 files, numerical behavior, the application, native execution or Torch. W0 through W3 were not restarted, W5 was not started, and no original ZIP/TAR was reopened. The already frozen original job log was used; no GitHub log was reacquired. Root alone publishes refs.
