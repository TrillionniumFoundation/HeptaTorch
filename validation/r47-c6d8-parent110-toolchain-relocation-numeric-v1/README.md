# Exact c6d8 parent110 and toolchain relocation

The original c6d8 index and all 110 source/client members were copied from desktop to a new ai395 working directory without changing their bytes. The original compiler and linker were copied as data, preserving mode 0500 and verifying complete SHA-256, ELF64/x86_64 identity, ACL and xattr metadata. No compiler, SOURCE gate or native workload was executed by this relocation.

## Actual outcomes

- Parent archive: 7,611,998 bytes / e3b4933233f6e2aa291bdb48ea3d9a42aa913bdc7d3ed26ed6cebdfcff7149db. Decoded archive: 34,274,455 bytes / 58b4f7f28b4e9d97b418b6643eaf78010b04f630193dad2b0f434487c3a183ff.
- Parent materialization: actual exit 0, 0.199896622 seconds; all 82/14/14 members and original index independently reread unchanged.
- Compiler: 729,088 bytes / b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f; copy exit 0.
- Linker: 450,560 bytes / 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68; copy exit 0.

## Exact ai395 locations

Base: `/home/qq/HeptaTorch-work/r47-complex32-c6d8-parent110-recovered-numeric-v1`.

`ORIGINAL_STATIC_SOURCE_INDEX.json` preserves the original 44,162-byte c6d8 index. `PHYSICAL_INPUTS.json` maps all original members to `candidate/source82`, `candidate/client14`, and `candidate/canonical-client14`. The original archive is `ORIGINAL_PARENT110.json.zlib`. Tool data copies are `toolchain/stack-module-compiler` and `toolchain/stack-linker-session`.

## Evidence and scope

Raw host reports, index, map and stdout/stderr preserve original UTF-8 bytes. Original tool-return JSON text is retained when available; structured observations are labeled separately. Full structured tool-copy requests include both binaries' exact base64 payloads. The parent source archive and large 110 members remain host-pinned and are not embedded in this metadata package. It does not claim an offline source reconstruction.

The initial nonabsolute `python3` request was rejected before process launch; rejection and correction remain. A readonly PTY experiment completed, but its reader returned 16,384 bytes despite a larger requested limit; the first-page and terminal observations remain. Successful transport used version-pinned binary reads for the first 2 MiB and 48,000-byte raw / 64,001-byte base64 text parts thereafter. All 12 target chunks and final upload SHA are retained. Derived transport/working copies are create-only and fully reread, with no per-file fsync; final reports explicitly retain that choice.

These records establish exact data relocation only. Every model, SOURCE, cold-build and native qualification requires its own execution and binding.
