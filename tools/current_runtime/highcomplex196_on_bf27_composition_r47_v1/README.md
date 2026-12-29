# High-rank complex196 composition on bf27

This capsule composes the original 38-function high-rank C64/C128 candidate and its two selected `_rankn.py` edits onto the exact bf27 three-fill parent. It includes all38 complete before/after bodies, precise reversible spans, both complete selected clients, all source inputs, executable JavaScript review and every observed scalar row.

Status: source composition and scalar review complete. Full structure, model, SOURCE, cold, native, Owner and original196 qualification are all null. No host process was launched and no Git ref was changed by this task.

## Parent and delta

- Parent index:39,023 bytes / `bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452`.
- Parent runtime:15,685,131 bytes / `7214fc172750d5ad1521dbef62b682de9e75f82e522dd097e5a2860764b2fd93`.
- Changed population:38 HIA functions in17 existing owners, plus two selected clients.
- Function delta:+294 assignments,+32 blocks,+25,105 UTF-8 bytes. Each selected client grows by6 bytes.
- No new functions or physical units. All14 original limits and64 units remain fixed.

CURRENT38 is a complete extraction on index666e. COMPOSE checks every source input pin, the complete110-file parent membership and the reported bf27 structure proof; only manifest/runtime/resize/scan11 differ between666e and bf27. It replays all three precise fill inverses to derive bf27 before-images. This task did not reread all physical bf27 files or decompress the whole-parent inverse; that scope is recorded explicitly.

## Corrected composition defect

SPEC38 expands `hf_typed` from dtype5/6/13 to include14..17 for kind43 FP8 casts. The newer parent's tracked leaf selector uses `hf_typed`. Naive span replay therefore admits unsupported tracked high-rank FP8 plain leaves.

The composed leaf selector uses `hc196_hforiginal`, preserving5/6/13. The cast selector retains expanded `hf_typed`, preserving legitimate FP8 kind43 casts. Sixteen exact source-derived counterexamples demonstrate the naive defect and the corrected exclusion. Every existing selected row remains selected.

Current C32 geometry, client dtype13 admission, packed C32 arithmetic, C32 word preflight and the first-stage three-fill selectors remain intact. Original high C64/C128 geometry, byte widths, all-address accumulation preflight, dual-lane arithmetic, classification and release edits are composed with precise spans. SPEC45's extra seven getter/Owner changes are not included.

DIFF_MAP maps every original before/after pin to the bf27 before/composed after pin, owner, edit metadata and added callees. COMPOSITION_SPEC contains all complete text and inverses.

## Complete review tables

| Table | Rows | Relation checked |
| --- | ---: | --- |
| selectorRows | 21,888 | No-grad, audit and fill domains |
| counterexamples | 16 | Naive FP8 leaf defect and corrected exclusion |
| rangeRows | 152 | Existing5/6/13 union with7/8 |
| geometryRows | 513 | Preserved geometry plus bounded high7/8 |
| ownedRows | 1,368 | Owned leaf/view type union |
| classRows | 2,052 | Preserved classification plus named high7/8 |
| widthRows | 133 | C64 width8/C128 width16, other widths unchanged |
| arithmeticRows | 38 | Current tags including C32 tag13 unchanged |
| writeRows | 1,920 | FP8 word255/256 and C32 preflight |
| clientRows | 38 | Selected client gates add only7/8 |

Selected rows change no-grad24 to40, audit56 to72 and fill14 to22; old selector removals are zero. The no-grad addition is exactly16 FP8 cast rows in this domain. These are scalar source-cone observations.

The review ran in a functions JavaScript isolate in3,233ms, with zero host processes; CPU time was not measured. EXECUTION records the prior result-storage retry. The38 complete before/after functions pass local defined-value and internal edge/return type checks. These checks do not validate external call ABI, aggregate SSA/CFG, imports, global reachability, budgets or generated code.

SCALAR_REVIEW executes exact scalar cones extracted from the function text. Descriptor fields and explicitly listed call results are independent boundary inputs. It does not execute raw memory, graphs, Owner, mutation, reference observations or native code. Geometry data-only results above rank64 do not imply admission; a separate column applies the unchanged outer bound. An internal helper preflight does not imply outer no-grad route permission.

TABLES_INDEX specifies columns, domains and encoding. Tables are complete JSON Lines, one array per line. Uint64 values above Number.MAX_SAFE_INTEGER are decimal strings. SCALAR_SLICES records source cones; reproduction reparses exact source constants using BigInt.

## Reproduction

The example expects `files` to map capsule-relative paths to complete verified UTF-8 strings. It performs no filesystem or network operation.

```javascript
const functionFromText = raw => (0, eval)("(" + raw + ")");
const B = functionFromText(files["BYTE_TOOLS.js"])();
const keys = ["SPEC38", "CURRENT38", "BF27_INDEX", "COMPLEX_FILL",
  "HALF_AUDIT", "NOGRAD", "PARENT666E_INDEX", "BF27_STRUCTURE_REPORT"];
const inputs = Object.fromEntries(keys.map(k => [k, files["inputs/" + k + ".json"]]));
const candidate = functionFromText(files["COMPOSE.js"])(inputs, B);
if (JSON.stringify(candidate, null, 2) + "\n" !== files["COMPOSITION_SPEC.json"])
  throw new Error("complete composition mismatch");
const makeReview = functionFromText(files["SOURCE_REVIEW.js"]);
const R = makeReview();
const local = Object.fromEntries(Object.entries(candidate.functions).map(([name, f]) =>
  [name, {before: R.parse(f.before.text).structure, after: R.parse(f.after.text).structure}]));
const observed = functionFromText(files["SCALAR_REVIEW.js"])(candidate, makeReview);
for (const [name, rows] of Object.entries(observed.rows)) {
  const raw = rows.map(row => JSON.stringify(row)).join("\n") + "\n";
  if (raw !== files["tables/" + name + ".jsonl"]) throw new Error("table mismatch: " + name);
}
```

COMPOSE has fixed complete pins for all8 inputs. It checks the old SPEC38 inverses, current whole before-images, composed whole inverses, original signatures and exact38+2 population. Verify artifact integrity before evaluating any program.

## Integration obligations

Bind the actual complete110-file bf27 parent. Match each whole before-image, replace bodies in runtime and their physical owners, rebuild exact imports/manifest and verify aggregate/owner agreement. New callee symbols appear in DIFF_MAP. The parent's separate capacity changes are outside this38-function capsule; the combined image must obey all original limits.

The matching/canonical selected clients have6,567/6,350-byte before-images and6,573/6,356-byte after-images. Source82's third historical `_rankn.py` mirror is6,554 bytes with a different pin; it remains unchanged. Do not overwrite a selected client with that mirror.

The original196 reference/Owner record pin remains25,802,326 bytes / `40ebfc4c216e9f0432ed6872fb02413fbfdddd730d1a8ffd8e2fe2e9d67a343c`. Its complete payload is not duplicated here and must be reused intact for actual validation. No observations are replaced or manufactured.

After integration, run the full aggregate SSA/CFG/call ABI/import/reachability and actual image/stack/source/unit budgets, then original196 numerical/Owner and actual SOURCE/cold/native observations against that same candidate. Current bf27 observations are separate evidence until the composed candidate runs.

## Custody

MANIFEST lists every artifact path, Git blob, UTF-8 byte count and SHA-256. LEDGER adds MANIFEST and is the parent's delivery object. Every newly created blob was fetched back in full and matched byte-for-byte and by Git digest. Existing inputs were completely read and verified before use. The publishing parent owns commits/ref updates.
