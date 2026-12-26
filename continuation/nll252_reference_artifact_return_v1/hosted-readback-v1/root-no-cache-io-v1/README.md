# HOSTED immutable evidence IO without a global body cache

The future reference artifact reader requires raw_body_cache_bytes=0 and functions_store_evidence_bodies=false. This adapter implements that IO contract. Every read fetches and verifies the complete Git blob anew. Every reader write returns the exact CREATE pin before the reader's awaited external journal and complete GET. The module keeps counters and write-prefix strings only; no original body is retained in a map or Functions store.

The original capture helper dd7 remains unchanged. Supply io.forCapture(onCapturePin) and the metadata-only load/store wrapper: each capture write follows CREATE, awaited pin journal, full GET; the raw tool-response and terminal cache keys are omitted. Once budgets, intents and complete-capture metadata pass through unchanged. Root must not independently store fetched evidence bodies elsewhere.

Only the known2,227,036-byte fixed SOURCE wheel manifest uses a large-source reconstruction. Its exact published manifest and six physical parts are read completely, order and offsets checked, then all original identities verified. Other physical blobs stay below1MiB. This is unrelated to acquiring a wheel or artifact.

Bind exact capture/preservation prefixes from genuine new consumer metadata, pass the reviewed identity helper, journal only pin metadata, durably reserve one original log and one entry, and preserve every older CLOSED target. Use the bare IO for the HOSTED reader and forCapture only for the unchanged capture helper. Do not supply ordinary R4Fix:Body caching IO for actual evidence.

Ten new mock-backend fixtures passed25 assertions covering complete repeated GETs, empty UTF8, corruption, scope, oversized input, journal order/failure, global-body filtering, wrong CREATE identity and malformed pin. These are synthetic IO fixtures, not original archive or reader runs. They are closed and cannot be replayed as a peer's own tests.

The module, carrier and real caller binding still require independent review before an actual HOSTED entry. No actual target is supplied here.
