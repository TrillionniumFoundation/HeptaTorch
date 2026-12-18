# Complete 3485-to-canonical800 source admission

This package checks the complete fixed F64 factory candidate against the original
canonical800 source. It exposes the existing `verify(actual, bind)` callback
interface and a standalone source-only command.

```sh
python3 -I -S -B tools/current_runtime/f64_factory3485_original35_v1/check_source.py \
  --source /absolute/aggregate.hepta \
  --output /absolute/new-source-inverse
```

The admitted candidate has 11,574,785 bytes, SHA256
`97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c`.
The recovered canonical800 source has 2,664,217 bytes, SHA256
`aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c`.

## Complete source accounting

Every original function remains present. The callback independently parses all
3,485 candidate bodies and all 800 original bodies. It accounts for exactly 100
changed original functions, 700 unchanged original functions, and 2,685 additions.
It reconstructs the entire canonical source and the entire candidate, including
their headers, function order and all top-level bytes.

All 68 original numerical-core bodies in the fixed original source-delta input
remain byte-identical and retain their original SHA256 values. The callback
returns every changed-body pair and every added-body digest. A complete textual
inverse alone does not prove behavioral equivalence for the 100 changed bodies.

## Original implementation and physical inputs

`basis-source_inverse.py` is the complete original image16 callback from commit
`0eed51343a919fdf15775ef25a3b4135dfda0519`. The new callback is derived by exactly
eight recorded edits: the selected source identity, exact population counts, and
candidate-specific descriptions. The original parser, canonical source, 68-body
check, full-body comparisons and both complete round trips retain their original
implementation. The standalone entry reverses all eight edits and checks every
original callback byte before invoking the new callback.

`basis-inputs.json` pins all three original repository dependencies by byte
count, SHA256, Git blob and mode. The entry binds stable physical file identities
and rechecks them after the complete inverse. It rejects linked or changing
inputs and requires a new canonical output directory.

## Actual verification

The retained actual source entry exited zero and returned
`PASS_COMPLETE3485_TO_CANONICAL800_TEXTUAL_INVERSE_ONLY`. Its complete report
contains all changed and added bodies' identities and all nine physical inputs.
A separate independent-copy control accepted the complete candidate and rejected
ten altered source or custody inputs: candidate changes and truncation, altered
canonical/parser/core-manifest/callback/derivation bytes, hard links, symbolic
links and replacement of a previously bound file with a new inode.

The complete source comparison, production callback result, control result,
programs and original execution/terminal tool records are in
`reports/f64_factory3485_original35_v1/source-inverse-v1/`.
The retained report archives are deterministic gzip files with full byte/SHA
readback. They cover these source-only executions.

## Remaining original35 integration

The candidate's `command` body is the new explicit60029 wrapper. The original
command hook and routing guards must inspect its verified legacy delegation
under a separately proved source domain. The restored legacy97 parser also
differs from canonical800 and still requires the complete FE-domain proof.
This source entry does not assert those remaining source gates have passed.

The actual candidate still needs its own complete two-cold admission, all 33
original source gates, the original F64 matrix (1,124 cases / 1,175 sessions),
and all 35 original groups (16,365 cases), with their unchanged numerical and
physical checks. No historical numerical qualification is transferred.
