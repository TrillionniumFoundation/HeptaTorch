# Exact 3434 affinity regrouping

Status: PASS_COMPLETE_SOURCE_EMISSION_AND_REPARSE_ONLY. Native qualification remains HOLD.

The aggregate remains exactly 11,274,792 bytes / SHA-256 28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718. The grouping changes no function body, ABI, compiler, linker, Owner code, fixture or expected result.

| Complete source stage | Units | Cross-unit call sites |
| --- | ---: | ---: |
| Original first-fit partition | 62 | 33,229 |
| Ready-callee affinity seed | 62 | 32,558 |
| Selected result after 214 improving move/swap transactions | 62 | 32,057 |

The complete source has 38,626 call sites, of which 6,569 become local. The selected source prediction is 711 below the existing relocation capacity 32,768. This is not a measured ELF relocation count or a native link PASS. No claim of global optimization is made.

All four aggregate parts were received and verified through exact EOF and the combined whole-source SHA. All 62 original unit sources were reconstructed, strictly reparsed and matched to their original whole hashes, definitions, ABIs and dependency graph. All 214 selected transactions were replayed forward and backward; their before/after source metrics were checked on complete emitted units. All 60 original group memberships were recovered.

All 62 new sources were then emitted, strictly reparsed, frozen as Git blobs and completely read back. Their total is 11,776,741 bytes. All 3,434 aggregate bodies occur once and remain byte-identical. The original rng03 and owners modules remain unchanged, including their private symbol bindings. Total module-qualified definitions remain 3,462, global exports 3,445, and complete import declarations 3,817.

## Two separate source-limit layers

| Layer | Metric | Existing limit | Actual maximum |
| --- | --- | ---: | ---: |
| Original partition heuristic | Core definitions | 65 | 65 |
| Original partition heuristic | Assignment instructions | 3,600 | 3,600 |
| Original partition heuristic | Blocks | 1,000 | 999 |
| Compiler source envelope | Defined plus imported signatures | 256 | 217 |
| Compiler source envelope | Assignment instructions | 8,192 | 3,600 |
| Compiler source envelope | Blocks | 2,560 | 999 |
| Compiler source envelope | Bytes | 1,048,576 | 305,241 |
| Function source envelope | Blocks per function | 256 | 256 |
| Function source envelope | Function / block parameters | 16 / 16 | 12 / 16 |
| Function source envelope | Results | 3 | 3 |
| Object population | Planned object files | 64 | 62 |

The complete original 6,372-byte partitioner defines 65/3,600/1,000. The original 18,770-byte portable builder defines its distinct source-envelope limits; its functions metric counts definitions plus imports.

The unchanged historical builder template contains link_bytes=8 MiB. It is not the current adapted native linker budget: the existing adapter remains input32/image16/workspace32/stack8. The complete fixed linker was reconstructed and reversed through all three whole-function transactions implementing its prior nine constant edits. The f5.v472 relocation-capacity guard remains 32,768. Regrouping changes none of those sources.

Actual object-byte lengths, ELF relocation rows, link request/image sizes, stack-path checks and double-cold native execution remain required. Source predictions are not substituted for these gates.

## Evidence and replay

complete-plan.json contains dependency_constrained_regrouping plus the full unit ABIs and DAG. historical_dependency_constrained_first_fit retains the original grouping. The aggregate identity, prefix legacy202_3434_v1 and manifest profile are preserved.

complete-call-cost-graph.json contains all module-qualified callees and multiplicities, including originally local calls. selected-grouping.json contains the deterministic constructor, seed, optimizer and all transactions. complete-emission-review.json is the actual complete emission/reparse/inverse report; emitted-unit-sources.json locates every complete output. original-budget-review.json includes the complete budget reader and its complete original inputs and actual result.

emission-review-source.json supplies the full replay program, original strict parser and unit builder. Its persistence callback can operate read-only: select the generated unit by name in emitted-unit-sources.json, read its frozen blob, compare every byte and return the same locator. immutable-inputs.json binds every external input. The earlier local-search checkpoint remains available separately.

Production CI is owned by the root publisher. It retains the original 3434/first-fit source checks, regenerates selected units from the frozen mapping, checks all bodies/ABIs/imports/budgets, then runs the unchanged compiler/linker and original double-cold gate. It need not repeat optimization search.

This source review executed no HIA VM, Python, compiler, linker, native application or Torch. Earlier actual-native failures remain unchanged.
