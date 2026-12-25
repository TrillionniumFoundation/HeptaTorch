# Actual main4393 link failure: bounded read-only diagnosis

The captured run 51747926549 / job 159973869031 compiled all 64 units successfully and then the fixed linker exited 2 with complete empty stdout and stderr. The first cold build failed; this package does not alter that result.

## Established evidence

The complete original terminal was reconstructed from its six immutable UTF8 parts and matched its three identities. Its payload population is 131 complete UTF8 files, 16 complete binary objects, 107 index-only entries and 218 missing entries. The 85,662-byte build report is retained here byte-for-byte. The 20,739,684-byte link request is index-only; the other 48 object bodies have not been reconstructed.

The exact original builder frames the request as eight magic bytes, three 64-bit fields, four entry-name bytes, and one 64-bit length for each of 64 objects. Its 548-byte overhead and the actual 20,739,136 object-byte sum reproduce the reported request length, below the unchanged 33,554,432-byte link-input cap.

The observed maximum stack path is 475,664 bytes; adding the original 4,096-byte reserve gives 479,760 bytes. The separate 9,101,360 sum of all frames is not a stack path.

## Fixed linker source

The image16 lock a5974ca69a5be6ad7e48571df7030a71f22c9d57 binds the actual 450,560-byte linker SHA-256 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68. The complete nine-instruction derivation from entropy HIA 6dd4d1c790aacdf1f4aff8244c1a1d82913f4bd0 yields bcd4670df2d8f0ba82e4b60140349fb5f3fade51, 307,129 bytes, SHA-256 cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c. The complete inverse matches the original source. Only f0, f1 and f5 change; all 44 definitions and their order are retained.

The historical cold-pair JSON e2748b3e3bab4b33aff1b52c427fbbf8a632022b explicitly associates this HIA and this native identity on both sides. This diagnosis reads that entire document, not its individual 415 inputs or all historical process streams, and does not rerun the tool build. The legacy-session image16 lock describes a different 446,464-byte native and is excluded.

The fixed upstream filter template comes from TrillionniumFoundation/Hepta at f33d8da316de8fdf27b504371f1a5310997ff548. Its whole source and its whole official source contract are preserved as exact aliases.

## Rejection conditions

In the actual derived HIA, objects() / f1 rejects an allocated section whose aligned start or extent exceeds 16,777,216 bytes by returning zero. f0 then returns 0xffffffff; the fixed filter maps that result to exit 2. A capacity rejection is therefore consistent with the captured exit 2.

The later page-aligned readonly/writable total-size predicate returns 0xfffffffe and maps to exit 3. Other object, symbol, module graph, stack and relocation predicates also map to exit 2. The observed exit alone does not identify the first failing predicate.

## Conditional layout inference

Using the complete fixed SOURCE census, the observed 64 object lengths and the fixed canonical module/stack layouts gives a readonly text end of 16,910,019 bytes and a page-aligned image of 16,912,384 bytes. This is 135,168 bytes, or 33 pages, above the original image cap. The first conditionally crossing object is normalization_activation_interop_low_r46_v1.

The same formula matches all 16 available complete ELF objects exactly for aligned text size, metadata, stack record size and relocation count. Its use for the other 48 objects remains conditional on their actual bytes satisfying the fixed canonical layout. This package does not claim a recovered complete image, recovered missing object bodies, or proof of the first actual rejection.

The source census has 8,123 interface records, 8,251 symbol entries, 4,404 exports and 24,362 external calls. The corresponding count limits are not exceeded. Those counts do not substitute for the missing complete object validation.

## Shared successor scope

The complete 4395 and 4396 cold input contracts bind the same compiler, linker, builder, retained toolchain and original 14 limits. Their source images differ. No actual size, success, failure or qualification is transferred from this run to either successor.

A future separately reviewed evidence-only change could persist each actual object's complete allocated-section layout and identity before invoking the unchanged linker. No such workflow or builder change is implemented here. No cap increase, failure bypass or new test population is proposed.

## Replay and author boundary

API: Function(entryRaw)()(IO, H), where entryRaw is replay.js. IO.read returns a complete pinned UTF8 string or {raw}; H.identity computes the exact UTF8 or byte-array Git blob SHA-1, length and SHA-256. The entry independently reruns the small diagnosis and compares pretty-printed JSON with two-space indentation and one final newline against findings.json, byte-for-byte.

Author replay: 1,492 checks, 29 complete unique inputs, 4,735,657 bytes. The sealed entry reproduced the full finding exactly. This is static source/evidence review; no CPython, compiler, linker, HIA image or runtime workload was executed. No closed-job log or artifact request was made.

The author also authored the earlier cold-workflow wrappers. This package is an author-side diagnosis, not a second-party audit. All fixed input pins and all 64 conditional rows / 16 complete ELF observations are included in findings.json.
