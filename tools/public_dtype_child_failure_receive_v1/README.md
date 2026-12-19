# Fixed public dtype child failure receipt

This independent receiver reads the existing artifact from run 50498801739, job 155817303115, attempt 1, at c4f1a0488f6a2093b6b2c2ac7ac4f39620f1d280. The original public dtype application failed at step 28 after installation succeeded. The original traceback identifies the unchanged completed_owner predicate; no child return code or stderr has yet been received by this source preparation.

The fixed artifact is 17316177714, hia-public-dtype-frontend-50498801739-1. Its whole ZIP is 1,476,356,046 bytes with SHA-256 0229dd326b2bfcd796e670a19f539dc6a43060a0ee515a70d0c70e6b0c7ac79e. It contains native-evidence.tar, manifest.json, and SHA256SUMS. The original log records 43,838 TAR members and 3,844,681,746 regular payload bytes; the TAR SHA-256 is 8d8281b6cf37d6fb618c0aca1ce0e77aa326faffab930e8a3b40579637a83b9e. The exact TAR length must be received from its complete ZIP directory and authenticated manifest; it is not guessed.

## Complete original bytes

The original download and ZIP implementations remain byte for byte unchanged. The receiver calls the complete original ZIP structure and raw DEFLATE/CRC reader with output=None, so it does not materialize or read a multi-gigabyte TAR into one additional byte string. It releases the ZIP byte string before the original streaming TAR reader performs a second complete pass directly through the cached ZIP. That pass verifies all members, modes, links, ordinary PAX metadata, payload hashes, padding, and EOF. The whole ZIP is streamed and rehashed again after selected files have been independently read back. The complete ZIP remains in a separate cache outside the uploaded output root.

The complete original manifest, checksum text, official run/jobs/artifacts before and after, source custody, ZIP/TAR receipts and every selected original byte are retained. Selection includes the full public frontend application and installation subtree, original and installed package sources, 46 exact source snapshots, and the full frontend source contract. The full TAR pass separately binds all 165 inherited workflow source SHA-256 entries. Neither the installed activated profile nor its library identities are replaced by the historical pending source profile.

Each recorded original child contributes its complete owner request, owner receipt, supervisor stdout/stderr, and child stdout/stderr when those files actually exist. Missing or invalid original receipts are explicitly recorded; they are not fabricated. The diagnostic reproduces the original six first-predicate clauses and records later identity/input observations. It does not alter any original predicate, rerun the owner, or reinterpret a failed computation as success.

## Limits and transport

The original 8 GiB archive bound, 256 MiB manifest bound, 16 MiB selected-file bound, 64 MiB selected-total bound, 1 MiB complete stream, 16,384-character chunks and 4 MiB encoded-total gate remain explicit. The receiver adds a maximum 256 exported files and 384 MiB raw export bound. Every contiguous raw part is at most 675,000 bytes. The original strict twelve-field base64-zlib transport is used unchanged, including one complete stream for an empty stderr.

All proposed files, the complete inventory, and every chunk are counted before any chunk is emitted. An exceeded limit preserves the full inventory and original files in the uploaded receipt artifact and fails. No report field or original byte is cut to make a limit pass. An actual recovery size refusal would require a separately reviewed transport profile.

## Execution and scope

The four CLI inputs are --producer-root, --output, --cache, and --source-lock-sha256. Source and contract identities are verified before the token is used. The token is supplied only to the read-only receiving step. No archived Python, HIA, native binary, compiler, linker, or Torch code executes. The unchanged original helper definitions are loaded as complete pinned modules under non-main names, including the original HTTP redirect handler class.

The workflow is independently triggered by this receiver namespace. It does not rerun the failed dtype workflow, build a new library, change the current Tensor or autograd source, modify an acceptance registry, or write refs. Its successful outcome would mean complete receipt of the fixed failure evidence only. Public dtype qualification remains HOLD until the actual original process failure is understood and the genuine public entry succeeds in a subsequent authorized run.

This preparation has performed hosted JavaScript source construction and inspection only. The new Python receiver, archive download, original child-byte receipt, and workflow remain pending.
