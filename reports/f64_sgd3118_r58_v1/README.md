# F64 SGD on exact unified3112

This package contains two explicit source stages. The first adds low-rank F64 SGD on the existing opcode 9, preserving its binary32 learning-rate wire. The second routes clone operation 17 through the current complete seed-copy contract. Every other elementary operation delegates to the entire current F64 step body.

Parent: 10,173,445 bytes, SHA256 `2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17`, 3,112 functions.

SGD-only stage: 10,183,612 bytes, SHA256 `7ee051633ed3086a62ebaa9763decbbca7060f0864fb90e0abf2c7df39cbb0ed`, 3,117 functions. SGD plus clone-seed stage: 10,184,529 bytes, SHA256 `a19cd1efb072d4fc73b1f4618309640deb5fd482a5e23323555a5c0ea92d6bfb`, 3,118 functions.

The complete source inverses, call arities, acyclic dependency graph, unchanged external ABI and the same 17 complete read-only closures passed. Two actual cold builds of the 3,118-function stage passed with 59 units and 184 complete products each. The 11,669,504-byte ELF has SHA256 `c3ee6929f8aa2062c82bb82c670019b53a75990ae3f69bc92dadd2f7fb309993`.

No current-image SGD32 or F32 application execution had been launched when the cloud disconnected. The separately indexed fixed Torch32 worker was requested once on desktop as job `1a2850f95b7-774e-2a0e`; launch status is UNKNOWN. A read of the original identity reported its remote job directory absent; that does not establish a numerical outcome. The request is not replayed here.

The original 2975 native32 result remains 6 PASS / 26 FAIL: 234 version-field differences and 32 logical-byte plus 32 storage-byte differences. All 1,407 native files, the reference32 record, complete 2975/2976/2977 HIA source versions and specified support/build inputs were captured as 1,488 physical files (88,808,749 bytes), then independently restored with zero original-path reads, zero child processes, original file modes and unchanged FAIL status. The older reference record reports the original eleven predicates but lacks its worker receipt and full installation before/after inventories. This scope is preserved explicitly.

Persistent Library copies contain the complete 481-file current cold build and the complete 1,488-file historical packet. Their full save receipts and SHA256 identities are in this report directory. A later attempt to apply Library-returned xattrs was rejected when the cloud disconnected; the successful Library uploads are unaffected.

Build entry: `tools/current_runtime/f64_sgd3118_v1/build.py --project <eight-input project> --parent <exact3112.hepta> --compiler <pinned compiler> --linker-image16 <pinned linker> --output <new directory>`, under actual Python `-I -S -B`. The project dependency contract is included; no runtime qualification or default-profile change is inferred from these source and cold-build results.
