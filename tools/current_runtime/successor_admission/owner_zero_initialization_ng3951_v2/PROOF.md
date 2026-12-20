# Fresh pinned zero-initialization contract binding

This is a new source and byte verification after the executor filesystem reset. The loss receipt preserves the old SDK responses but does not reconstruct missing old reports or physical input ledgers. All physical identities in this package belong to the fresh restoration.

Nine complete upstream source files are bound to their original Git objects. Five complete native/build inputs were restored from the already published Half archive, including the 48,246-byte NG build record. The verifier checks their complete SHA-256 and mode, the existing compiler profile, the whole owners source/object pair and all bytes of the independently disassembled object text.

The canonical buffer.try_new opcode declares zeroed allocation on success. The whole pinned calloc authoring sequence is parsed and compared as an AST, then all 149 helper bytes are regenerated with the pinned encoder. The object contains those exact helper bytes and the fixed free helper after its complete local function population. Every decoded instruction byte is compared with the actual object. Four current allocation call sites, including make_trial, target this helper. Four changed semantic source variants must be rejected without relying on their input hash mismatch.

The helper checks multiplication overflow, zero size, header-add overflow and the signed allocation bound. On positive success it requests anonymous private read/write mmap with a null hint, adds a 16-byte private header, stores only eight bytes before the returned payload, and returns the payload at mapping+16. Under Linux x86-64 mmap and instruction semantics the payload remains zero. Zero-length payloads are empty, under the canonical opcode and existing compiler contract. The Linux syscall semantics and whole existing compiler qualification remain explicit dependencies; this package is not a new ISA or whole compiler proof.

The actual objdump process is newly executed and its complete request, stdout, stderr and terminal result are retained. The native compiler and the native application are not rerun. This narrow contract does not establish descriptor ownership, allocator global induction, Source33 admission or default-runtime promotion. Later migration composition must separately prove fresh owner separation, all copy/write extents, and the pending-release state transition.

Run in a freshly restored package with Python assertions enabled:

    python3 -I -S -B verify.py --output /absolute/new-output

The output directory must not exist. The verifier saves full before/after input ledgers, its executed source, full mutation sources and the complete deterministic proof.
