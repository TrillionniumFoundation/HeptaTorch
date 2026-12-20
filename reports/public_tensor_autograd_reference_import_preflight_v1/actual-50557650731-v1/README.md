# Actual CPython Autograd importer preflight

The fixed push run 50557650731, job 156000633567, attempt 1 at 47c4ea3c0f0139a9eb36b333b0fbef45a81dd0f0 completed successfully. The complete official run/jobs/artifacts, the entire 46,761-byte job log and the exact 25,839-byte original CPython report are retained here.

The original checker executed under CPython 3.12 with -I -S -B. All three old importers reproduced their specified ValueErrors. All three corrected real import paths loaded the fixed common.py successfully: run.helper(), read.helper(), and reference.C. The 13 complete before/candidate inputs, all seven physical fields before and after, both full helper origins and the seven original production candidates are bound by 521 independent checks. Unsafe integer lexemes, including physical nanosecond timestamps, were preserved exactly.

The report is the single original stdout JSON record emitted only after the producer wrote and fully read back report.json. Its exact ASCII payload and producer newline are preserved; no report fields were dropped or normalized. The official artifact is 17337929027, 3,217 bytes with SHA256 148176cf5b1fb826bb7910dd8b730f60a3f8f569e39975fda472296bb7a87c7c. Its ZIP bytes were not downloaded and are not claimed received.

A fresh immutable-blob replay read 14 complete objects (279,536 bytes) and reproduced the complete 124,134-byte admission result exactly. It did not download the original log again or execute Python, Torch or native code.

## Scope and formal publication

This closes only the actual three-importer preflight. It admits the seven already frozen source candidates for Root's publication after checking their exact current beforeimages. All seven afterimage blobs are unchanged from the source repair Ready e94bb3e57629081fca6ee8ad1abfbe7ad8e11777. The original long-run failure 50547036279 remains a failure. No new numerical, native or Torch qualification is claimed. This receiver did not write refs or start the long workflow.

## Replay

Load fixed-inputs.json and replay.js. Call replayActualAutogradImporterPreflight(packet, readBlobRawString), where the callback takes one immutable Git SHA and returns its complete raw UTF-8 contents. The replay verifies every fixed identity, parses original JSON without rounding large integers, reruns the 521 actual-report checks, and requires complete equality with the original captured admission and report.
