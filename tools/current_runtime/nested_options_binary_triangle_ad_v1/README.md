# Combined signed Int32 binary and triangular autograd source

This package composes the complete `nestedint32binary_2375` and `nestedtrianglead_2380` siblings into one `nestedbinarytrianglead_2384` source. Both siblings are rebuilt from the same complete `nestedint32unary_2371` source and its byte-identical source-admission record. The original sibling constructors, fixed source hashes and accepted parent profiles remain unchanged.

The resulting function count records native source composition. It does not measure completed PyTorch API or derivative contracts.

## Exact composition

| Complete source | New functions relative to 2371 | Changed common functions |
| --- | ---: | ---: |
| Signed Int32 default binary 2375 | 4 | 1 |
| Original triangular autograd 2380 | 9 | 6 |
| Combined 2384 | 13 | 7 |

The binary extension retains the original I64 implementation and adds four complete Int32 functions for add, subtract and multiply. Its sole common-function change is `rankn_i64_default_command`. The triangular AD extension retains five complete original kernels, four renamed current fallback functions and six explicit public-command or generic-graph hooks. All seven changed common-function names are disjoint. The other 2,364 common function bodies remain byte-identical.

`compose.py` reruns both entire sibling constructors, compares the reconstructed bytes and complete proof objects, and requires both full 2371 ancestors and their admissions to match. It constructs the union from the entire 2380 source, replaces the one binary command with the exact 2375 version, and appends the four exact binary functions. It independently restores the entire 2380 source, the entire 2375 source including its original function order, and the entire common 2371 source. Every selected function has a whole-body identity and an explicit sibling origin.

The final source undergoes complete SSA checks, ABI bounds, a complete call audit against the original RNG dependency, and complete call-closure reporting for all 16 introduced or modified entry roots. The report lists actual common-body differences within those closures. Source-level compatibility requires subsequent numerical execution on this image.

## Retained native behavior

The binary operation remains opcode 150, version 1, actions add/subtract/multiply, Int32 dtype 7 and ranks zero through 64. Data words are four bytes; dimensions, offsets and strides remain full eight-byte words. Its existing same-dtype and no-gradient policy is retained.

Triangular AD remains opcode and graph code 60011, version 1, Float32 dtype 0, ranks two through four and signed 64-bit diagonal offsets. It uses the original generic gradient entry 57. Its complete original first-contribution, graph release, input and output policies are retained. The original no-gradient triangular forward entry 60010 and both Int32/I64 unary implementations remain in the combined image.

The combined source retains the current per-node dispatch, shared-gradient and lifetime policies. It introduces no session-family selector or external runtime dependency.

## Complete construction and artifacts

`derive.py` restores the whole original 25,504-byte 2380 coordinator through nine declared edits. It retains all complete source reconstruction, process supervision, failure streams, input custody, partitioning and two-cold-build checks. It builds the 2380 and 2375 source siblings as separate retained stages from one 2371 stage, then executes the four-input union composer.

`build.py` loads the exact pinned derivation and runs that complete coordinator. The paired reader in `tests/nested_options_binary_triangle_ad_v1/binding.py` restores the original whole 2380 reader through 18 explicit edits. Every original source, object, manifest, process stream, inode and artifact predicate remains. The reader reruns the four-input union composer, both sibling constructors and all of their ancestors, independently repartitions the final source, and compares both complete cold builds.

The workflow `.github/workflows/hia-nested-options-binary-triangle-ad.yml` pins 25 complete producer files, retains the 249 assertions from the original AD workflow with explicit current-image adaptations, carries forward the entire 46-assertion binary-specific source span and checks the union separately. It requires both original source preflights, the new combined source preflight, a rebuilt pinned compiler and both linkers, two fresh 2384 cold builds, and complete archive readback.

All whole builder, reader and workflow changes are reversible to their complete original sources. `workflow-edits.json` records every workflow edit, its occurrence count and both whole-file identities.

## Numerical acceptance still required

A successful cold build establishes the exact source and executable identities. Full numerical acceptance requires new execution against that executable:

- Both original 2,559-pair binary populations: 15,354 matrix requests, both complete raw readers, original huge-empty geometry cases and the unchanged real 56 MiB allocation-failure and same-process-recovery gates.
- All original 906 triangular AD inputs and 3,624 backward comparisons, complete physical replay, both original memory budgets and the saved-gradient corruption control.
- All original 4,944 no-gradient triangular forward inputs and 12 resource sessions.
- Original backward-driven training 48 and every one of the existing 86 parent stages.
- Explicit cross-operation graph tests for generic entry 57 and typed entries 217/221.

The original 2366 forward recovery failure at 20 MiB remains open. This package preserves that original requirement. No historical numerical result is transferred to the new image; the source and cold-build workflows do not claim mixed-operation graph qualification, Int32 autograd or a full PyTorch rewrite.
