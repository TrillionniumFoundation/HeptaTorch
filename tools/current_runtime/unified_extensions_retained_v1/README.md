# Unified extensions and retained gradients: source-only profile v1

This independent profile combines exact extensions2537 source
`a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a`
with exact retained/F64-AD2504 donor
`f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b`.
Both derive from the fixed complete2414 source. Existing images, protocols,
qualification reports and numerical failures remain unchanged.

## Protocol and complete source proofs

The new table preserves extensions60017 argmin/max,60018 typed copy,60019 any/all,
60020 differentiable clone,60021 differentiable layout,60022 min/max and60023
mixed comparisons. Retained gradients use the independently versioned opcode
60024. The dispatcher matches the opcode directly; it never guesses a protocol
from argument values. All old retained response/status fields and error paths
survive the explicit60018-to60024 migration.

The compositor re-executes all eleven unchanged extension composers using159
complete frozen Git source files. It requires their final source to equal the
entire supplied2537 parent. Both input images have complete byte inverses to2414.
The result has a complete2537 inverse and recovers every2504 function from actual
candidate function bytes through explicit header/name/opcode or predicate
inverses. No original function body is copied into the recovered projection.
Only the original inter-function source bytes supply that projection's layout.

All seven conflicting functions are named in the report. Complete prior bodies
are retained through explicit fallback aliases. The F64 rank-N dispatcher admits
the union1..6 and12..15; all reserved fields, refusal states, lookup, allocation,
response and rollback branches are preserved through whole-body inverses.
Existing60021 layout kernels are reused, including the original22-function
population's inverse to60017. The release chain preserves F64AD, retained,
layout, clone and previous release behavior through whole-body aliases.

Five separate validation projections preserve the complete original Row and
Version predicates while removing error writes only from the readonly copies.
The Row copy's malformed-row branch returns0; the original operational
`retained_row` still writes error9. The root-structure copy uses the existing
`rankn_readonly_version_at_least` helper. Root-valid, chain-depth and view-valid
copies call those readonly versions. Only the shared node and descriptor
validation wrappers use this new chain. Original retained command, backward,
getter, release and all21 non-alias retained functions remain byte-identical
apart from the explicit namespace/protocol migration.

All five complete copies and both wrapper-call bindings have full byte inverses.
The original readonly opcode allowlists are unchanged; entire original and
retained/shared validator closures are checked. Two private source controls
restore the original Row or Version error-writing path and must be rejected by
the same checker. The public `tversion` and operational `retained_row` functions
remain unchanged. The first source-only attempt that failed the original
closure due to `root_valid -> retained_row -> terror -> putw` remains preserved.
Actual malformed Row, Version, handle and full Owner boundaries require a later
native gate on the final composed image.

## Qualification boundary

This package performs source composition only. It checks full function
populations, local SSA definitions and uses, branch/direct-call arity, all direct
callees and equality of external dependencies. It does not compile a native
image, run Torch, execute numerical or ownership tests, close resource gates or
promote the default runtime. The original F64-AD VJP is retained, including its
known numerical failures. The separate FMA/forward-rounding repair is not
included in this version.

Every execution requires a fresh output directory and preserves complete FAIL
source-admission JSON on error. A later candidate must bind the final mathematical
repair and perform new cold builds and complete same-image numerical, ownership,
resource, refusal and protocol regression gates. No ancestor PASS is transferred.

```sh
python3 -I -S -B compose.py \
  --parent /exact/extensions2537/aggregate.hepta \
  --donor /exact/retained2504/runtime.hepta \
  --ancestor /exact/common2414/runtime.hepta \
  --source-repository /frozen/reconstruction/repository \
  --output /fresh/source-only-result
```
