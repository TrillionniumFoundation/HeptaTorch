# Floating direct-view VJP: HIA source1556

This successor extends the frozen1555 Half/BFloat16 direct-view vector–Jacobian product to Float32 and Float64. The complete HIA source is `source-v4/aggregate.hepta`. It adds one dtype-width helper and changes seven complete bodies; all1548 other parent functions are byte-identical. `whole-derivation.json` retains every complete changed endpoint and the whole source inverse.

## Implemented behavior

The wire166 operation accepts dtype0/F32 (4 bytes), dtype4/F64 (8 bytes), dtype5/Half (2 bytes), and dtype6/BFloat16 (2 bytes). It uses the real width for storage bounds, byte alignment, view offsets, zero initialization and seed-word scatter. The AD view header admits these four floating types. The existing F64 audit uses the common AD-view admission path, preserving its other checks.

The supported input is a rank5–64, nonempty, contiguous leaf base with a direct nonoverlapping view and an independent no-AD seed of matching dtype and shape. The seed can have noncontiguous or overlapping read-only strides. The conservative view nonoverlap predicate is a sufficient condition and can reject some valid layouts. Storage is bounded to262144 elements and ordinary allocator limits still apply. The operation returns a new contiguous no-AD leaf with independent Storage and Version, fills untouched base coordinates with zero, and scatters the exact seed words at view coordinates. Lookup retains the1555 input-readonly behavior after live Version changes.

General backward scheduling, overlapping-view accumulation, higher-order derivatives, arbitrary view chains and a complete upstream derivative contract remain unfinished. The internal1556-function count does not measure2590 upstream native declarations,688 derivatives or17 full subsystems. The canonical800 entry is unchanged.

## Completed checks in this publication

- Whole deterministic source regeneration reproduces5097111 bytes and SHA-256 `447d9539edfb72349f3a8ed7f7c800881f844628f99ef4760b023b45bfbba4f7`.
- The original frozen parser and partitioner accept the entire candidate and30 source units. All eight changed or added bodies pass the bounded local SSA/call/effect checker.
- The complete HIA model, with the original Owner implementation and no substituted HIA helpers, passes F32 case24 and F64 case36. Both genuine two-command late-failure rollback cases also pass. All input witnesses, output17 fields, independent identities, releases and complete transaction Owners are retained under `model-wide-smoke-v1/`.
- Both additional F32/F64 Version0→1 probes pass real wire163 mutation, direct whole-Owner readonly lookup, wire166 VJP, all input witnesses, output17 metadata and release checks. Their eight complete Owner states are retained under `model-wide-version-v1/`.
- `recipes48.jsonl` freezes the original24 Half/BF16 recipes and24 matching F32/F64 geometries. The remaining46 candidate-specific cases remain incomplete after an executor session change. Their terminal status and unarchived records are unavailable; their completion is not claimed here.

These are local source/model results. This candidate has not executed its own remote SOURCE gate, native compiler/ELF, or a pinned Torch reference. Qualifications of other source versions do not transfer.

## Reproduce locally

From this package, run the following with fresh output paths:

```sh
python compose_floating_vjp.py --output /tmp/floating1556-source
python verify_ssa.py source-v4 /tmp/floating1556-ssa.json
python verify_parser.py source-v4 /tmp/floating1556-parser.json
python run_local_model.py --output /tmp/floating1556-smoke --indices 24,36 --late
python version_probe.py /tmp/floating1556-version
```

The source composer defaults to the sibling published1555 aggregate and checks its entire byte/SHA/Git identity before editing. Frozen generators, parser basis, original model harness and original24 recipes are retained. The original version probe is provenance only; the new version probe executes only1556.

The two `whole-Owners.json` archives store complete compressed Owners as canonical base64 with compressed and uncompressed identities. `restore_model_owners.py` reconstructs the `.owner.zlib` files and any named original `.bin` states in a fresh directory while verifying a single bounded stream and all complete pins. The JSON case records and full Owner bytes are evidence of finite model behavior, not native execution.
