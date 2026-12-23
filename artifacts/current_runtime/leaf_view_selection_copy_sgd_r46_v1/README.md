# Cumulative HIA Selection, Copy and SGD: 4,066 functions

This source increment composes Selection/group and Copy/SGD implementations with the published 4,026-function leaf-view, seed-operand, F32 and F64 fixes. Its reversible source package is [rankn_leaf_view_selection_copy_sgd_r46_v1](../../../tools/current_runtime/rankn_leaf_view_selection_copy_sgd_r46_v1).

## Source and actual cold builds

The functional composition changes 28 existing functions and adds 40; 3,998 prior bodies remain identical before layout localization. The final layout localizes 3,772 calls in 349 callers to five existing equivalent getw helpers and moves three complete functions between units. The complete 47-file forward and 47-file reverse transformations pass. The independent typed SSA, CFG and call/return ABI audit covers all 4,094 scoped core/support bodies.

| Product | SHA256 or census |
| --- | --- |
| Runtime: 13,703,287 bytes | `0e6e4414c307772fdc4245bde602c507e5556e7efdf247eb1c1e8248dfecb1ba` |
| Manifest | `b6f262f84acf2759791c4b748507e9894128761c3d2fa0a6f69bd624538d0d9f` |
| Executable: 15,495,168 bytes | `42545a2a7414310e9f7a2580c1999513c5864b76c9842a6ab97caf4ac61aaec5` |
| Functions / units | 4,066 / 43 |
| External calls | 29,351 of 32,768; 3,417 available |
| First cold receipt | `6337d3b6e252a8c8d8401710dbdaca0113db111b691f51ca6971f6c30f1a96e1` |
| Independent second cold receipt | `f2334df11613adbba3730fd68abcb1c198280e65b5c4a4e64158361828e7e73e` |

Both fresh cold builds execute 43 compilations and one link. All 88 tool processes succeed with complete stream EOFs. Every object, the exact link request and executable match byte-for-byte. The original compiler, linker, stack inspector and all 14 limits remain fixed. The original cold reader receives four explicit metadata changes: source root, manifest path, image identity and the complete object pin map. Every other comparison AST is retained. A separate complete canonical800/current4066 source inverse is included.

## Regression scopes

These recorded executions use the same 42545 executable and the published fourteen-module memory-format V3 client (MC3).

| Original gate | Actual result |
| --- | --- |
| 2,130 cases plus 14 protocols | PASS; 358,756 fields, 2,134 sessions, 145,518 frames and 204,865 commands |
| 116-case cumulative regression | 112/116 behavior; 116/116 lifetime; 116/116 wire/replay |
| high16, low16, construction20, direct10, ctor16, roles2, mask16 | PASS in the original scopes |
| Original Node20 | Four original behavior differences retained |
| Original35 / 16,365 | New two-cold/source admission prepared; full runtime gate remains open |

New public Selection/Copy/SGD client qualification is recorded separately. The baseline group44 run exposed an implicit-seed lifetime defect; its repair has a separate native source/image identity. Capability claims, Copy/Saved/Clone cumulative integration, remaining original35 domains and default promotion remain explicit gates. Results from this executable are never transferred to another image.

## Complete evidence and restoration

[complete/INDEX.json](complete/INDEX.json) and [complete/VERIFICATION.json](complete/VERIFICATION.json) describe all 33 selected roots: 15,217 files, 2,597 directories and 460,684,797 original bytes. All selected members are included. The producer compares archived payloads with every original, executes the actual restorer into a fresh directory, compares every restored byte and mode, and rechecks all nine original physical identity fields.

The archive is 8,800,508 bytes, SHA256 `a78d58a34f21819787002e3d412213c81f1b72119ae4aaf90084e29b39f067ea`. It preserves source transformations, both complete cold builds, original case rows and failures, requests/responses, owner snapshots and original process receipts. The installed Torch environment remains an explicit external dependency.

Use fresh absolute paths on Linux x86-64:

```bash
ht_repo=/absolute/path/to/HeptaTorch
ht_evidence=/absolute/path/to/fresh-evidence
ht_next=/absolute/path/to/fresh-4066-source

python3 -I -S -B "$ht_repo/artifacts/current_runtime/leaf_view_selection_copy_sgd_r46_v1/complete/RESTORE.py" \
  --archive "$ht_repo/artifacts/current_runtime/leaf_view_selection_copy_sgd_r46_v1/complete/evidence.tar.xz" \
  --output "$ht_evidence"

python3 -I -S -B "$ht_repo/tools/current_runtime/rankn_leaf_view_selection_copy_sgd_r46_v1/apply.py" \
  --basis "$ht_evidence/build/source-leaf-view-seed-operand-joint-r45-v1-r2" \
  --output "$ht_next"
```

The applier also supports `--reverse` into a fresh directory. [qualification/FREEZE.json](qualification/FREEZE.json) records the complete source, product, authority and regression bindings. [SOURCE_TRANSFER.json](SOURCE_TRANSFER.json) inventories the standalone source files and report copies.
