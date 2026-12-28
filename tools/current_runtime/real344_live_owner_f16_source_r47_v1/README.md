# Low-rank F16 live Owner admission on the fixed real344 parent

This component updates `native_half_cast_fill_audit_r47_v1` on the exact
`7f855762…` source parent. The existing low-rank selector admits BF16, C64,
C128, and complex-half casts. It omits F16. The new complete HIA body includes
F16 while preserving the existing high-rank branch and the complete graph
validation call.

The selected new state still requires a live previous header, rank at most 4,
dtype 5, requires-grad exactly 1, kind 64162, zero view flags, and graph result
exactly 2. The selector uses the previously validated R51 range 5–8 together
with dtype 13. The existing high-rank branch and everything after it are
byte-identical. The component adds no import, relocation, or function, and
reduces the selector from 111 to 108 instructions.

## Actual verification

The isolated Python model and exact application completed in 34.333179328
seconds with exit 0. It checked 39,672 candidate states, the unchanged original
14,076-state R51 model, 16 candidate selector mutations, 10 original R51
mutations, and 8 exact-application mutations. Every check passed.

Of the candidate states, 39,612 preserve both the full return value and the
entire external-call trace. All 30,799 high-rank states preserve those results
and calls. Twelve newly accepted sampled states are in the intended low-rank
F16 scope. Invalid headers, graph results, ranks, view flags, and kinds remain
rejected under their original conditions.

The actual run read and hash-checked all 64 source units from the fixed parent,
applied the one whole-function replacement in memory, and inverted the whole
modified owner. The other 63 source units stayed byte-identical.
`APPLY.py` exposes `apply(units, spec)` for the explicit source composition;
it rejects an altered parent, altered body, wrong owner, duplicate definition,
and silent reapplication.

## Reproduction and evidence

`MODEL.py` executes the complete before/after HIA bodies through the unchanged
interpreter in `original/FROZEN_VM.py`. Its oracle explicitly receives the
header-valid, graph-valid, and descriptor-valid callee results; the model does
not substitute for native Owner validation.

`RUN_MODEL.py` is the exact host runner used for this result. It receives a
JSON payload through its argument chunks containing the source-parent record
and the exact file bodies. Its original input hashes, parent paths, and full
64-unit read set are recorded in `actual/ACTUAL.json` and
`actual/MODEL_REPORT.json`.

The complete 12,074,659-byte state/return/call-trace stream is included losslessly
as `actual/COMPLETE_MODEL.json.xz.b64`. Base64 decoding yields 84,176 bytes;
XZ decompression restores the complete JSON stream. Both layers and the
uncompressed stream have explicit byte counts and SHA-256 values in the report.
The actual run performed a complete compression/decompression equality check.

This component has passed its bounded model and exact parent application.
The combined HIA source gate, new native cold build, and new original344 gate
are separate downstream requirements. No previous native qualification is
transferred to the new body.
