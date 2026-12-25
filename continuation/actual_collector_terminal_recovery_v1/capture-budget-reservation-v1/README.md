# Current closed-budget reservation

The actual two-job capture exposed a stale pre-await ledger snapshot. Both original captures and their repaired 98-key union remain preserved. This explicit helper successor rechecks the latest closed-job and closed-legacy ledgers after retaining metadata, then records the reservation without yielding before the log request. It also rejects an exact job reserved while the original call awaited metadata.

Root capture calls remain sequential. The same factory API and exact job checks, one-GET intent, complete response retention and terminal-part identities are preserved. No new log or artifact request was made for this source review. After restoring the older bootstrap, load this complete `create.js` into `R309:JobCapture:HelperCode` before future capture use. This local synchronous reservation is not a distributed lock.
