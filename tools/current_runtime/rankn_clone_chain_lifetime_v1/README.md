# Native clone-chain lifetime repair, exact2670

This increment repairs two concrete native lifetime defects observed on exact2667. It is a source and paired-build publication. Numerical qualification of exact2670 is still pending at publication time; no preceding numerical PASS is transferred.

The source SHA256 is `549ddc0f1296e69e09c80df52c396213e4f0b0c20c659b6e5066d808bc326d4b`; the ELF SHA256 is `ae0511f7470be6b8dafe9221f52675d54abe2fe5c550ce3a64f43b74ff38e90b`. Two actual cold builds produced 51 compilation units and 160 complete products each. Every first/second product is byte-identical. The source composer recovers every byte of the exact2667 parent.

## Native changes

`rankn_clone_ad_backward` now retires the private canonical view seed immediately after its final contribution read. It leaves the external seed unchanged and uses the existing finish-command collection path.

`graph_collect_since` redirects only its two existing Tensor-row release sites through `clonelifetime2667_gc_tensor_row_release`. That helper preserves a row only for a live F32 clone of rank 5 through 64 with zero public owners and positive incoming graph references, and only after the existing complete `rankn_clone_ad_copy_valid` and `stridedchain2414_incoming_valid` predicates both succeed. It preserves the previous legacy-family and nonclone paths. Direct callers of `tensor_row_release` are unchanged. This is not a general exemption for intermediate rows.

Both changed functions retain complete original aliases. One new helper is added. All other 2,665 parent function bodies are byte-identical. No descriptor field, opcode, external machine dependency, mathematical kernel, numerical comparator, or Owner observer was replaced.

## Preserved evidence and limits

The original exact2667 complete chain168 run attempted all 168 cases: 16 completed with full agreement, and 152 retained their original capture failures. Its complete report and authoritative exit-1 terminal streams accompany this increment. The two diagnosed failure classes are an intermediate clone row released while an incoming edge remains, and an unretired canonical view seed after backward. Failed records remain failed.

The unchanged 168-case differential covers direct and view-prefixed chains, ranks 5, 16 and 64, clone depths 2, 3 and 9, both clone memory formats, both release orders, and four backward calls per case. New exact2670 chain168 and original720 executions are separately bound to the new source and ELF. This publication does not assert their completion.

The rank and finite F32 input admission, bounded retained-view admission, supported external seed rules, and lack of create_graph support remain explicit. Full PyTorch replacement, a unified full compatibility gate, GPU support, and unrestricted graph coverage are not established by this increment.

## Complete source and executable artifacts

`byte-artifacts.json` identifies the exact full HIA source and the first cold-build ELF. Their named base64/XZ artifacts decode to the stated complete byte counts and SHA256 values. The independently emitted HIA source, complete aliases, original paired builder, source composer and build reader are also included. The primary build and source-admission reports are original bytes, not summaries.

Only immutable Git blobs are created by the publication producer. It performs full Git GET and byte comparison for every item. The root integrator alone updates the repository branch.
