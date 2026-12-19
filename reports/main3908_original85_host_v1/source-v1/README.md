# Fixed original3908 85-report host receipt

This source receives only the already emitted streams of run 50547972043, attempt 1, head ee663170e1e036bee5cabbeef0fc295bc97c37cd. The three complete immutable logs and official run/jobs/artifacts remain their existing Git objects. No new Actions, ZIP, gzip, TAR, compiler, native, or Torch execution occurs.

The original target remains failed run 50541854499 and artifact 17330789273. Its original 85 files contain 33,665,062 bytes in 114 original report streams. The original combined encoded total 6,714,624 remains above its 4 MiB inline limit. The three read-only receiving windows carry those same files once, 48 complete receiving metadata files, and three complete inventories: 133 current files, 210 compressed streams, 687 chunks, and 65,935,972 decoded bytes including inventories. The three plaintext terminal JSON records are retained separately from the encoded stream budget.

Every window keeps the original 1 MiB raw stream, 16 KiB chunk, 16 MiB complete file, 64 MiB selected bytes, 256 exported files, 384 MiB raw export, 3 MiB original encoded and 1 MiB receiving metadata encoded allocations, and 4 MiB combined encoded bound. Inventory encoding is included. Original report ranges remain at most 900,000 bytes. Metadata ranges remain at most 675,000 raw bytes and may split UTF8; the host joins one complete file before strict UTF8 decoding, without altering its bytes. Complete file identities and every original range and compressed identity are checked.

The unchanged strict 12-field decodeChunks implementation verifies each exact original record, Base64 extent, compressed identity, DEFLATE EOF, Adler32 and whole raw identity. Whole fixed log identities protect their optional logging-prefix BOMs: five actual rows, including both mid-log rows. No payload normalization is performed.

The host binds every selected file to both the original manifest and full export plan. All 16 complete receiving metadata files per window are retained. Historical seven-field physical rows and current extraction/source rows are separate. Unsafe integer and decimal lexemes are preserved exactly; generated metadata rejects unsafe Number values. The full producer TAR reports retain all 3,480 original rows and their complete header/PAX report bytes. The host binds those reported rows; it does not claim an independent ZIP/TAR read.

## Execution and storage

Use executeNative3908Original85(ready, context) from the exact executor. Context supplies readBlobRaw(sha), createBlobRaw(raw), load(key), store(key,value), optional notify(event), mode, and the explicit reviewed authorization. Reads must return genuine complete remote raw strings; creation must return the actual Git blob SHA. No filesystem or process API is used.

The mode decode-and-persist creates one guard, validates all source and official inputs, freezes and genuinely reads back START, and calls the receiver exactly once. Each complete file is synchronously captured before storage, saved in complete UTF8 parts of at most 675,000 bytes, and fully read back before advancing. Identical byte objects may reuse a readback already performed during this invocation. Every logical path retains its own complete index. Only one window log and one complete file are actively decoded at a time. This is a bounded data model, not a claim that total JS heap equals 16 MiB: the log, encoded chunks, one metadata JSON DOM, current byte/string representation, and small source/receipt maps also occupy memory. The full 65.9 MB decoded population is not accumulated.

A write timeout or failure never triggers another create call. The one permissible recovery inside that write is a complete read of its predetermined Git SHA; if unresolved, the captured bytes and full IO history remain and the run stops. A captured final result may later use explicit persist-captured-only after any pending unknown IO is resolved. That mode cannot call the decoder. The complete final return is captured before final result storage. A runtime replacement requires a separately reviewed recovery; it is never inferred from a missing live store.

## Source evidence and limits

The source review binds 17 producer files, all 3,480 original manifest rows, all 85/114 original report entries, all current official metadata, and the complete source-only log censuses. It includes exact unsafe-number serialization checks and does not invoke the decoder. replayNative3908Original85HostSource(ready, readBlobRawString) freshly loads the fixed source/evidence and recomputes the complete source review.

At publication preparation there is no actual START and no report payload has been inflated. Full native, ELF/stack, application, or numerical qualification remains HOLD. The original failed native run and all previous failures remain unchanged. Root is the sole ref publisher.
