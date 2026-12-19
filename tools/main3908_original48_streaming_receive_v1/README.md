# Fixed 1071-original streaming recovery

This separate profile reads only artifact **17332949059** from original run **50545500536**, attempt 1, head **d55c09edd8c77e1924d14a832266094072d8769e**. It never executes archived code, a compiler, a native runtime, an application or Torch.

The already received complete manifest has 4,467 members and 784,003,268 payload bytes. The fixed selection contains all 85 native reports plus the entire 986-file application subtree: 1,071 original files, 231,463,063 bytes. All 96 cases' seven original files come first: 672 files, 58,477,200 bytes. Stdout, stderr, requests, responses, snapshots and all other selected files are arbitrary bytes.

## Explicit separate large-file rule

The original 16 MiB whole-file predicate remains false. Only these two complete originals may exceed it, and admission also requires the exact fixed whole manifest identity and original mode:

* applications/step16x2/historical-reference/f64step16/restored/complete-originals.json — 16,940,568 bytes, SHA256 6e011429ef9327eec0cd7860d8e113675f0656eef76b237e2f80055da82ae41b.
* applications/step16x2/image-admission/report.json — 25,578,109 bytes, SHA256 8b7f45123d8bd60a2c2d2cb6e5879b7dbf7f0856fb34504d437c8c086aba9453.

The old global 64 MiB selected-byte predicate and the old 4 MiB single-inline-export predicate also remain false. This profile uses independent windows; it does not relabel the historical failure.

## Bounded reads and complete provenance

A read-only mapping exposes the fixed 174,544,980-byte ZIP to the original central/local/ZIP64/descriptor checks, with exactly one documented input-type adaptation. ZIP members are inflated in at most 1 MiB output blocks. All eleven members' exact sizes, CRC32, SHA256 and deflate EOF are verified and independently read back from disk.

The gzip is read in bounded blocks through its CRC, ISIZE and physical EOF. Its entire TAR is materialized on disk and verified against every original default-PAX header, original mode, payload SHA256, zero padding and final EOF using the unchanged original TAR reader. Every selected whole file is independently stream-hashed. The full original selected population is never accumulated in a memory byte array.

The receiver applies an explicit 512 MiB address-space limit. This is a configured bound, not a claim about measured peak RSS. The ZIP mapping is explicitly included in that address space. Full metadata objects have fixed source limits; generated proof files are serialized incrementally. Temporary original ZIP/gzip/TAR and selected originals stay in the job's disk cache, outside the uploaded handoff.

## Preparation and delivery

Each original has contiguous 675,000-byte raw parts, including one zero-byte part for an empty file. There are exactly 1,301 original parts. Each is encoded with the unchanged twelve-field base64-zlib protocol, canonical base64, exact raw/compressed identities, chunk SHA256, and 16,384-character chunks. The index never decodes a binary original as UTF-8.

Preparation measures complete encoded lengths before emission. Windows retain the original 4 MiB encoded, 64 MiB selected and 256-file limits. The 4 MiB includes all window indices and actual delivery proof. The 64 MiB raw and whole-file-reference bounds reserve two complete 675,000-byte metadata streams; the final checks use the actual full index and delivery-proof lengths. Both metadata files also count in the 256-file cap. Each raw stream remains below the original 1 MiB limit. A 3 MiB data allocation reserves 512 KiB each for the complete index and later delivery proof. The original maximum of 64 windows remains enforced; the actual count is unknown until preparation completes.

One same-run handoff artifact contains the complete measured plan, collection, whole-hash manifest and prepared logs. Each delivery job binds the exact artifact ID and digest, the original prepare run/attempt/head/source lock, all handoff file bytes, and the complete selected index. It independently decodes and hashes every delivered arbitrary-byte part before printing the saved bounded window. It does not reopen the original ZIP/TAR or run an application.

The prepare plan and every window EOF must be retained. Whole original completion requires all declared part ranges and final whole-file hashes; a successful individual window does not grant numerical or runtime qualification. A future host receiver must hash each whole file incrementally and retain all original bytes without a 231 MB aggregate.

## Failures and controls

The workflow compiles all fixed Python sources and checks the complete source-owned 1071-file/1301-range selection before any original download. It includes eight metadata refusals for altered oversized paths, sizes, hashes or modes. These checks do not read a ZIP or execute an archived program.

Complete exceptions and tracebacks are retained. Prepared logs are flushed and fsynced; cancellation raises through the same failure path when Python receives SIGTERM or SIGINT. Always-run artifact steps preserve complete attempted results and available handoff files, including a partial spooled handoff after a preparation failure. If preparation fails before creating any handoff file, its attempted handoff upload may also fail; the separate evidence upload still preserves the original failure and available proof files. SIGKILL durability and successful exports after a budget refusal are not claimed. No automatic native or application retry is performed.

All current source claims are SOURCE_ONLY until the new workflow executes. The old successful run's 96-case summary is not substituted for any of the required original bytes.
