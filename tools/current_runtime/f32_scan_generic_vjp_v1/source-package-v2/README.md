# Generic F32 scan VJP source candidate

This packet adds generic per-node backward dispatch for graph opcodes **63320 (cumprod)** and **63321 (cumsum)**. It has **not** been compiled or executed as a native runtime. Root's fresh cold build and the frozen 68 / 47 / 480 regressions remain required.

## Result and scope

The reviewed source has 3,720 functions. Applying this delta adds exactly **16** helpers and changes exactly **two** existing entry bodies, producing **3,736** functions. If an integration source has 3,924 functions and all pinned original bodies match, the same delta would produce 3,940 functions. The applier always records the actual full input/output SHA and function counts.

The new generic bridge accepts F32 (dtype 0), rank 0 through 4, and legal scan axes. This is the existing four-axis generic incoming-layout domain. A valid higher-rank or non-F32 scan is rejected through error 5 in this generic bridge; the existing standalone scan path and its larger typed domain remain unchanged.

## Implementation

- `partial_apply_node` routes the two actual graph opcodes to `scanpartial_v1_apply`; all other nodes call an exact renamed copy of the original entry.
- `incoming_describe` adds an explicit unary scan owned contribution, kind 2, and preserves an exact previous implementation for all other nodes.
- The per-node VJP reads the incoming raw F32 seed at descriptor160 and writes the existing edge-0 workspace buffer. It never creates a Tensor, merges a gradient itself, traverses ancestors, retains/releases Saved, or modifies resource budgets.
- The bridge validates the active node, two-row unary workspace layout, disabled second row, logical shape/dtype/axis, original workspace bound, exact seed private hold, tagged buffer bounds, and disjoint seed/workspace ranges.
- Cumsum and cumprod keep the original arithmetic and reduction order. Cumprod zero terms use the edge buffer as temporary scratch and are overwritten by the final reverse pass.
- The original generic scheduler retains control of Saved checks, retained values, merge, graph release and failure-prefix cleanup.

## Files

`apply_delta.py` is the deterministic entry point. `build_helpers.py` contains the new guard/dispatch generators and explicit algorithm access adaptations. `hia_emit.py` only emits new HIA. `validate_hia.py` checks the emitted subset's complete block control flow, SSA local uses, branch argument types, call signatures and return types. It is a source checker, not the native compiler.

`original-functions/` contains all 11 complete pinned source functions used to generate the delta. `source-lock.json` fixes their whole bytes and hashes.

`candidate-source-v2/helpers/` contains every new function as a complete HIA body. `candidate-source-v2/inverses/` contains both complete original and replacement entry bodies. `algorithm-whole-body-inverses.json` contains every explicit forward edit and complete reverse reconstruction relation. `source-report.json` records all 18 checked new/replacement bodies and the unchanged original standalone scan family.

The complete reviewed baseline and complete generated runtime are provided through the source-pair archive described by `source-pair-index.json`; its base64 parts are exact binary-archive transport, not textual source excerpts.

## Apply to a separately pinned integration source

Run with a new output directory:

```bash
python3 apply_delta.py --source /absolute/runtime.hepta \
  --source-sha256 THE_FULL_INPUT_SHA256 --output /absolute/new-candidate-directory
```

The 11 whole original function bodies must match exactly. A different full source identity is allowed only when explicitly supplied and recorded, with matching original bodies and complete candidate call signatures. The applier rejects duplicate helpers, unrelated edits, partial inverses, mismatched source bytes, invalid block arguments, or an existing output directory.

A successful source report is not a transfer of native or numerical qualification. Original resource7, standalone scan, saved84 and all previous fixed-image qualifications remain attached to their original source/executable pairs.

## Validation status

Completed: full reviewed input SHA, all 11 original function pins, 11 complete algorithm/previous-entry inverse relations, both entry replacements, exact inverse reconstruction of the entire candidate, all original functions unchanged outside the two entries, all original standalone scan-family bodies unchanged, and static control-flow/type/call checks of all 18 new/replacement functions.

Pending: native cold compile/link, root's frozen 68-case shape matrix, the required Python 47 and scan 480 regressions, and concrete Saved mutation / retain / release / multi-branch / scan-chain lifecycle checks. A finite owned-dictionary source model will be published separately with its exact modeled boundaries; it will not be presented as arbitrary native execution.

## Preserved first-candidate failure

The first finite source probe found that the initial raw store returned the stored word, while the original cumsum lane requires a success flag of 1. The corrected accessor calls put4 then returns 1, matching the original typed-store ABI. This revision preserves the initial source report, complete raw-store body, and complete four-case probe in historical/. No native result is asserted for either source revision.
