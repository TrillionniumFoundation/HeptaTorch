# Gradient-mode view compatibility

This suite records actual PyTorch and HIA behavior for views created inside
`no_grad()`, subsequent arithmetic, explicit changes to `requires_grad_`, and
both native backward routes. The first capture exposes compatibility failures
in the qualified `310f6d8e` native image. Its failures remain part of the frozen
baseline for subsequent native repairs.

## Fixed populations and measured baseline

| Population | Cases | Exact observation matches | Lifecycle failures | Native frames |
| --- | ---: | ---: | ---: | ---: |
| View creation and three backward calls | 32 | 8 | 8 | 2,505 |
| Explicit gradient-edge changes and backward routes | 24 | 16 | 0 | 1,188 |

The 32 cases cross F32/F64, leaf/computed source, reshape/transpose/as-strided/
double-transpose view, and direct-view/post-view multiplication target. The
observer records logical value bytes, shape, strides, storage offset and size,
version, leaf and gradient metadata, storage aliasing, errors and warnings.
It uses a nonconstant gradient seed, repeats backward, clears gradients, and
performs a third backward.

The independent 24 controls cross source gradient state, enabled/no-grad view
creation, no change/explicit enable/disable-then-enable, and ordinary backward/
backward after an actual in-place SiLU operation. The SiLU operation exercises
the partial-backward route through the public frontend.

The reference is actual PyTorch `2.15.0+cpu`, commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, running under Python 3.12.
The native image is 14,565,376 bytes with SHA-256
`310f6d8e9404f81e53caf2fe49048891b945c9b561c5cc253a94877ec5de4968`.
All 13 Python modules are pinned and copied into each capture.

### Observed failures

All eight F32 post-view multiplication cases match. The eight F32 direct-view
cases execute backward when PyTorch rejects the missing gradient edge, and
their repeated-gradient runs retain objects after release. The sixteen F64
cases encounter failures in view construction, post-view arithmetic or direct
backward. Their early refusal does not count as compatibility success.

In the 24 controls, two cases wrongly execute backward without a gradient
edge, four report the wrong missing-gradient exception, and two report the
wrong exception when disabling gradients on a nonleaf. The explicit-enable
positive controls match. All 24 control sessions return their object counts
to the initialized baseline.

For every native case, an ordinary tensor is created and released before the
test to establish the lazy arena baseline. The observer preserves all 12
words and the full 96-byte result of native count command 54. It compares
Tensor, Storage, Version, weak, Saved and pool counts after explicit release
with that initialized baseline. This avoids treating persistent arena storage
as a tensor leak. An exact observation match and successful lifecycle cleanup
are separate requirements.

## Evidence and independent verification

`evidence/baseline/records.tar.xz` contains all 529 original regular files:
the two reference captures, native captures, exact client sources, original
observer/controller sources, all requests and responses, process terminals,
input identities, per-case observations and comparisons. The compressed
archive is 111,760 bytes; its uncompressed content is 4,139,622 bytes.
Its SHA-256 is
`1591eec9daacfc15a92e455d75204d2c797c2fa2c96ac0af2c0d1f2052d20fb4`.
The complete traffic is 56 native sessions, 3,693 frames and 5,085 commands.

Run the independent saved-record verifier from the repository root:

```sh
python3 -I -S -B tests/python_f64_grad_mode_v1/records.py \
  --archive tests/python_f64_grad_mode_v1/evidence/baseline/records.tar.xz \
  --receipt tests/python_f64_grad_mode_v1/evidence/baseline/receipt.json \
  --output /absolute/path/to/new-record-verification.json
```

The verifier checks every archive member, regenerates exact comparison
differences, verifies case ordering, complete client identities, unchanged
capture inputs, process exits and both EOFs, and parses every complete native
request/response envelope. Its `PASS_RECORD_INTEGRITY` result preserves both
populations' `FAIL` compatibility status. It performs no new native or Torch
execution. Both the original remote verification and an independent local
verification are retained.

## Native edge repairs

Two successive native variants were executed against both unchanged populations.
The fixed real Torch observations were reused; these variant runs performed new
native executions and did not regenerate the references.

| Native image | View population | F32 view subset | Explicit-edge controls | Lifecycle failures |
| --- | ---: | ---: | ---: | ---: |
| `034e28fa` | 16/32 | 16/16 | 20/24 | 0 |
| `48458589` | 16/32 | 16/16 | 24/24 | 0 |

The first variant checks whether a backward gradient edge exists before seed
allocation on both native backward routes. Status 12 identifies a missing edge.
Status 11 retains its existing history-accumulator meaning. The frontend maps
status 12 to the exact observed RuntimeError.

That guard exposed an existing state-transition defect: explicitly enabling an
already-requiring-grad no-grad view left its creation flags at 9. The second
variant sets the independent-edge bit, producing flags 11 while preserving the
no-grad creation bit. It also gives a prohibited nonleaf gradient-state change
its distinct status 13 and exact observed RuntimeError. All other validator
branches remain unchanged.

The four variant captures retain 923 files, 6,494,887 uncompressed bytes,
112 native sessions, 6,064 complete frames and 8,128 commands. The archive
`evidence/edge-v2-v3/records.tar.xz` is 111,112 bytes with SHA-256
`10f3796bb235a42bdfe68fa4f70d93d850f85c77be550b89f2510e7208f14b0b`.
It preserves the first variant's two explicit-enable regressions and the
remaining sixteen F64 failures in both variants.

```sh
python3 -I -S -B tests/python_f64_grad_mode_v1/records.py \
  --archive tests/python_f64_grad_mode_v1/evidence/edge-v2-v3/records.tar.xz \
  --receipt tests/python_f64_grad_mode_v1/evidence/edge-v2-v3/receipt.json \
  --output /absolute/path/to/new-edge-variant-verification.json
```

The same independent verifier checks both passing and failing captures. Every
capture includes its complete 13-module client, exact native profile, unchanged
observers, process records and full request/response streams. The final image is
14,569,472 bytes with SHA-256
`484585899910508bda6dd69cbb39ab46a46e6f555778c0971e0ab2d6988ca6ee`.

The exact four-function native repair can be reconstructed through
[the F32 no-grad native entry](../../tools/current_runtime/f32_no_grad_edge_native_v1/README.md).

## Actual execution

The native image can be rebuilt with the public entry documented in
[the joint native build](../../tools/current_runtime/f64_joint_native_r39_v1/README.md).
The exact 13-module frontend can be materialized through
[the qualified client entry](../../tools/current_runtime/f64_joint_partition_r39_v1/qualified_client_r39_v1/README.md).

With that image, client and the pinned PyTorch interpreter available:

```sh
python3.12 -I -S -B tests/python_f64_grad_mode_v1/run.py \
  --observer tests/python_f64_grad_mode_v1/observe.py \
  --qualification tools/current_runtime/f64_joint_partition_r39_v1/qualification_310f_v1/report.json \
  --bindings /absolute/path/to/qualified-client \
  --binary /absolute/path/to/310f-heptatorch \
  --output /absolute/path/to/new-view32-capture
```

`run_variant.py` runs either frozen population against an explicitly pinned
native/client profile. Its optional pinned reference result permits subsequent
native candidates to use the unchanged actual Torch observations. Every run
stores the exact profile, commands, closed stdout/stderr, terminal status and
input byte/physical identities. Output directories must be new. The original
32-case and 24-case observers remain unchanged when testing candidates.

These are new, separately identified populations. They do not recover the
identity of the earlier `independent_F64_no_grad_view_0016` counterexample,
change the earlier 6,379-case or 976-case populations, or establish full
PyTorch completion. The default native runtime and frontend selections are
unchanged by this test capsule.
