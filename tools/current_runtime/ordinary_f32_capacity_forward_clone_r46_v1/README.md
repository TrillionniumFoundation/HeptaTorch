# Ordinary F32 whole-function capacity components

This namespace contains the complete HIA sources, fourteen Python client files, and fixed compiler/linker needed to restore and independently build two ordinary F32 capacity components. Each component is derived from the same exact parent source. Both remain source-only qualifications; no native behavioral test score is transferred here.

## Exact scope

The forward component shares the complete common suffix of the ordinary F32 ELU, CELU, and GELU forward functions through two helpers in the existing unit. Its mechanical proof reconstructs all 27 original blocks for the three modes, including every opaque arithmetic call, memory operation, branch, and return. The original admission guards remain byte-for-byte intact. It preserves the 4,361 old function ABIs and owners and adds two helpers to unit 16.

The clone component retains the existing clone function ABI and owner and delegates to an already-present whole implementation. The proof compares both complete function bodies after exact function/callee renaming and compares the two complete getw alias bodies. The unique actual caller selects this entry only in its unchanged dtype-0 branch. One exact typed import is added on an existing module edge.

All fourteen original limits remain unchanged. The two components were separately cold-built with all 64 objects newly compiled and the original linker. Each image is 16,728,064 bytes, 4,096 bytes smaller than the same 16,732,160-byte parent. Their respective unit text reductions are 3,062 and 4,023 bytes. These independent gains must not be added to predict a combined image. Neither component modifies or executes the stopped F64/high-rank route.

## Restore, prove, and cold-build

Run with Python 3 on a Linux x86-64 host. No package installation or network access is required. Use fresh output directories outside this namespace and outside the restored source root:

```sh
python3 -I -B -S restore_source.py --output /tmp/heptatorch-f32-capacity-source
python3 -I -B -S verify_source.py --root /tmp/heptatorch-f32-capacity-source
python3 -I -B -S REBUILD_SOURCE.py --root /tmp/heptatorch-f32-capacity-source --kind forward --output /tmp/heptatorch-forward-cold
python3 -I -B -S REBUILD_SOURCE.py --root /tmp/heptatorch-f32-capacity-source --kind clone --output /tmp/heptatorch-clone-cold
```

The restore script checks exact namespace membership, every shard and archive member, all source bytes and modes, and the deduplicated blob set. The verifier checks all three complete 82-file source trees and all three 14-file clients, replays the full function proofs, verifies every original ABI and owner, and reverses each entire component to the parent source and client trees. The cold builder verifies all 65 products against their original exact identities, reconstructs the complete linker request, and checks original limits and relocation counts. It never executes the generated HeptaTorch image or PyTorch.

`SOURCE_BUNDLE.json` describes all restored files and exact binary toolchain identities. `functions/` exposes the complete changed, replacement, and supporting HIA functions directly for review. `proofs/` contains the complete mechanical transformations and their outputs. `QUALIFICATION.json` records scope, original evidence digests, and independent review digests. Private original paths, machine addresses, and raw private execution logs are not part of this source namespace; their unmodified originals remain bound by the private handoff.

This package does not claim full PyTorch parity or completion. Behavioral qualification of any cumulative image requires that image's own frozen controls and actual results.
