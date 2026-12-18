# b753 complete source bridge

`source-bridge.py` retains the original `compose(parent_source)` API and uses the existing sibling `runtime-config.json`. In a consumer, that configuration supplies the actual `cold_root`, complete current source pin, complete fe365 parent pin and full `source-out/source-admission.json` pin. The cold tree continues to use `source/`, `source-out/` and `cold/original-cold.py`.

The published 630-byte runtime configuration in this review directory is explicitly a **local pure source fixture**. It is not the native160 runtime configuration. The native consumer must supply its own actual configuration, source index and complete cold/reference admission.

## Executed result

The independent source review exited 0 and recomposed all 11,157,158 bytes of b753. It repeated every original SSA check for all 3,400 functions, retained the 2,047-slot bound, checked the complete original dense parser (37,123 blocks and 157,300 instructions), and repeated the original full call ABI and DAG checks. All 3,397 unchanged whole parent functions matched; only binary, node_valid and backward changed, and no HIA helper was added.

The old native80 bridge was also called on the same new source-only inputs. It actually refused the new 3400-to-3400 population at its original ordered-population assertion. Its unchanged whole source is retained.

The first independent-review invocation used a relative request pathname and failed the review's explicit absolute-root assertion before reaching the source bridge or static gates. `attempt-v1/execution.json` preserves that exit 1. The successful second invocation uses the frozen absolute argv in `request-v2.json`; neither bridge nor review code changed.

## Preserved original obligations

The complete original constant-leaf helper and each of its complete old callees are checked, alongside the complete callee-set equality for the three changed functions. All original retained helper checks remain, with explicit additional whole Saved/leaf/release checks. All existing backward blocks remain in order; only the two dispatch blocks redirect, and exactly five routing blocks are added. The two complete old negate calls remain; the sole extra call belongs to right-only subtraction. Multiplication, division and cleanup block bodies remain exact.

The independent source review checked the entire original 59-file package and 53-file source index, replayed all 18 complete old source inverse chains, and replayed the new ten-edit whole-file bridge inverse. It preserves the original 277-entry helper manifest and the whole unmodified binding function that performs the original disk-source checks. This review did **not** repeat those 277 physical-source reads, run the complete native consumer, admit a new native image or run the original reference reader.

## Integration

`reports/singlelinear3400_source_bridge_r156_v1/actual/integration-inverse-rows.json` provides the complete immediate row, the complete ancestor row with the ten new edits appended, and the whole original native80 bridge text for `basis-singlediv80-source-bridge.py`. The consumer owner must append those exact rows, bind the new module in the complete source index, retain all other original helper/observer checks and use the actual current runtime configuration. The module is not a shortcut around cold, reference, Owner, lifetime, frame or numeric gates.

All code and inputs were frozen and fully read back before the successful source-only execution. The 27 local fixture files and all 23 original producer/parent inputs were reread unchanged. The H64 capsule contains all 22 source files and the original cold reader; `source/original-local-config.json` is the local fixture's `source/config.json`. The complete source and all source-out evidence are retained. File identities and the actual path-bound fixture are recorded in `fixture-manifest.json`. The complete fe365 parent is recoverable by the full three-function inverse from the frozen b753 source.

No native, Torch, runtime observer, debugger, physical memory model or tensor calculation ran. The original cold-builder module was loaded solely for its original stable file-reader function; its main function was never called. No numeric or family qualification, default runtime promotion or full PyTorch rewrite completion is claimed.
