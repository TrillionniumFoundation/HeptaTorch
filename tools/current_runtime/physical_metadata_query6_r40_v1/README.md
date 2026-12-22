# Physical metadata query6

This exact source/frontend successor to query5 prevents ordinary physical metadata reads from refreshing a differentiable view and detaching its retained gradient from an older graph. Autograd getters retain their real refresh behavior.

## Reproduce

The source parent is the complete query5 profile with runtime SHA256 1022eeaf8a5f8284832a4204d463b79a41f1b00e50925333aef6e14d313ff125 and manifest f54b3dfa6e025b2ba8cb30fd3639ff2b8013ab063ac599b90572e3be05397ac0. Its separate parent package is planned at tools/current_runtime/gradfn_query5_source_r40_v1. This delta does not contain or substitute an unrelated runtime.

Run Python in isolated mode with site and bytecode writes disabled:

    python3 -I -S -B apply.py --basis /absolute/query5-source-root --output /absolute/new-query6-source-root
    python3 -I -S -B apply.py --basis /absolute/new-query6-source-root --output /absolute/restored-query5-root --reverse
    python3 -I -S -B apply.py --basis /absolute/query5-client/heptatorch --output /absolute/new-query6-client/heptatorch --frontend
    python3 -I -S -B apply.py --basis /absolute/new-query6-client/heptatorch --output /absolute/restored-client/heptatorch --frontend --reverse

The source root contains tools/current_runtime/build.py, tools/stack_budget/inspect_stack.py and the complete tools/current_runtime/source tree. Both modes require a new disjoint output. All input/output bytes and nine physical file fields are checked. The transform does not compile, run a native owner or import Torch.

The package carries complete before/after bodies for five functions, complete manifests, twelve ordered frontend edits and both thirteen-module indices. Actual source-only validation restored all 45 source/tool files in each direction and all thirteen frontend modules in each direction. Optimized execution, an existing output, a wrong parent and a tampered function carrier were each actually refused.

## Native behavior

See ABI.json. Query6 uses a singleton 96-byte HTINSP01 frame, opcode96, public handle, query6 and five zero reserved words. Success returns dtype code and exactly forty payload bytes: dtype, itemsize, incarnation, leaf marker, view marker.

The session gate spans opcode13 plus query6 for low ranks, and opcode147/action2 plus query6 for rankN. Native metadata marks stale no-grad-created F32/F64 views. is_leaf checks that physical marker first, then calls the existing autograd metadata route for admitted non-stale values. Query0/query2 refresh, query4 version and query5 Node semantics are preserved. No tensor elements are computed in Python.

Only publicinspect_frame_v1, publicinspect_view_v1, publicinspect_lookup_v1, publicinspect_typed_body_v1 and complex_command_refusal_v1 change. The complete runtime has 3,941 functions in 41 units: five changed bodies and 3,936 unchanged. No functions are added or moved; ordered callee sites and all module interfaces remain unchanged. Source and actual ELF both contain 32,768 external call sites, leaving zero relocation headroom. The cold build used 41 compiler processes plus one linker. All original fourteen limits remain fixed.

## Finite qualification and preserved failures

The original physical24 isolation was rerun against this exact frontend/image. All24 were captured, all lifetime checks passed and all saved-wire replays were byte-identical. Ordinary physical metadata/requires-grad/snapshot reads preserve retained gradients3 then6. Explicit autograd queries retain their prior refresh effects.

The separate52-case boundary plan has48 passes and4 preserved failures. Thirty geometry cases and all eighteen protocol cases pass. The four failures are tracked F32/F64 as_strided construction at ranks5 and64, before query6. All52 wire replays are exact. Eight separate old/new constructor controls reproduce identical status7 refusals on query5 and query6. This identifies the gap's provenance without closing it.

The first boundary observer called nonexistent tobytes(); its failed measurement is preserved. The second changes only those three calls to the actual to_bytes(), retaining every case and expectation. The earlier query6 implementation used ordinary HTORCH03 framing and failed setup. Its original reports are preserved. Current v2 uses the correct inspection frame and locks both metadata reads.

The separately owned original2,130+14 regression has actually passed on this v2 profile; its checker and evidence are separate. ROOT owns the original40/28/ROOT24 qualification. This packet does not transfer any result to a later image or frontend.

EVIDENCE_INPUTS.json pins the complete encoded and decoded evidence files. Compressed files use deterministic gzip followed by base64. Large raw native traces remain at the original private paths; complete report pins and saved-wire replay results are retained. Original durable job request/stdin bytes are preserved. Later status/log reads are labeled later observations: earlier tool envelopes lost in a functions-runtime reset are not synthesized.

## Exact products

| Product | Bytes | SHA256 |
|---|---:|---|
| native owner | 14925824 | f7c9234554daef2cc5254f3a6743e428685323b44049d10adaf27cd6c8ad9b92 |
| runtime.hepta | 13001343 | 5fd64d922afe5b6b44b89f807c0db58775a10636cf070e5d14561385d660906f |
| manifest.json | 9207 | 0070dad703913841736e095b6b7c7143443fa8e435f41f87b6b893184861e505 |
| build.json | 67321 | 91dafabd5368f40de4f6f35440772a476aa9d58d6d711c1bf39c0c3ae9591929 |

The paired frontend index is1649 bytes / 7fad8e845a0bf6a8508e406ae267e587aa90a17e2e67168832a9c3ce7f7c5923. Only _tensor.py, _rankn.py and _native.py change.

Complex query5 behavior and general tracked rankN views remain separate work. There is no new Torch reference capture here. The inherited finite oracle's original installation receipt is not admitted as a production oracle. All seventeen global gates remain HOLD; full_pytorch_rewrite_complete is false.
