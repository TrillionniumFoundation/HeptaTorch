# Complete original Bool window1 custody receiver

This receiver reads the fixed successful custody relay run 50492146079, job 155796888487, at commit 55749d3ec56845446a62d9a213a3c5bdf60bb872. Its two collections preserve the original run 50469059923, window1 job 155725689462. The log collection contains the entire 25,864,045-byte original job log plus eight custody records. The metadata collection contains all 22 original window1 metadata files, including the entire 30,113,850-byte original manifest, plus ten custody records.

The producer's original ZIP is 30,646,374 bytes with SHA-256 addb41bf7436e7b1703a98ca39d9fb57df95ca025a75db71f578e7cfd9b361b0. This host receiver receives the log and metadata exports. It does not decode that ZIP or receive the 187 original body files. Native application semantics remain pending.

## Run

Evaluate prepare.js as a function body and call the returned function with the complete fixed-inputs.json text, an asynchronous immutable Git-blob reader, and the exact identity.js exports. Preparation reads and hashes every whole fixed input, checks complete official run/job/artifact context, replays all source/index/base64 controls, and constructs a fresh receiver. Then call prepared.reviewer.receive("log", readBlob, onFile, onProgress) and the separate "metadata" mode.

The reader must return the whole raw UTF-8 blob. The payloads are canonical base64. Every encoded part, decoded original part, and full assembled file is hashed independently. Both index layers, full file order, contiguous byte coverage, original physical integers, and the complete official before/after responses are checked. Large physical integers retain their exact source lexemes. All source, source-lock, workflow and actual relay context fields remain bound to the producer's complete records.

The log mode has 47 payloads in two partitions; metadata has 76 payloads in three partitions. Each partition remains at most 32 MiB including its own index and, for the final partition, the collection index. The combined collections are not represented as a single 32 MiB stream. One raw payload is at most 675,000 bytes / 900,000 base64 characters. Only one assembled original file is retained at a time; small custody JSON is parsed after full identity verification. Completed-file callbacks can immediately freeze durable receipts.

Source controls exercise known byte vectors, the exact payload boundary, 44 meaningful refusals, actual complete index populations, and unsafe-integer preservation. They do not receive original payloads. A later actual reception must preserve its full result or failure separately. The prior dedicated log connector failure and original global encoded-budget failure remain unchanged.

No archived Python is executed. No native or Torch application is rerun. No branch, default runtime, global coverage count, or acceptance registry is modified by these functions.
