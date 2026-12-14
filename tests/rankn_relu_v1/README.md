# Rank-N four-dtype ReLU validation

This new suite targets opcodes 186–189 on the standalone ReLU1681 image.
Its fixed matrix contains **1,706 recipes, 1,706 ReLU calls and 324,916 values**:
285 F32 recipes, 285 F64 recipes, 568 F16 recipes and 568 BF16 recipes. These
are population sizes, not passed-case counts until a complete run is retained.

The recipes cover every rank from 0 to 64, contiguous and permuted layouts,
offset and non-unit strides, overlapping inputs, zero strides, channels-last
geometry, empty and extreme-empty shapes, signed zero, infinities and NaN
payloads. Each half dtype covers all 65,536 bit patterns through both a vector
path and a stride-two scalar path. Separate vector-boundary recipes exercise
coalescing and the 32-element reduced-float prefix.

The reference program executes the pinned official Torch 2.15.0 CPU wheel with
AVX2 and one thread. It verifies the whole private installation before and after
collection while holding its exclusive lock, and retains the complete fresh
copy manifest. The copied-support file count belongs to that actual fresh
installation; the suite does not borrow the previous installation's count.
The unchanged verifier checks all 12,567 immutable Torch wheel members against
the original independent wheel anchor.
The collector additionally binds its actual Python executable, installation
prefix and loaded Torch package path to that verified private installation;
the native reader checks those bindings in the reference report.

Each native result is compared with all eleven literal Torch snapshot fields.
An independent exponent/sign integer oracle checks value bits using the actual
observed output strides. Output-layout prediction is not claimed as an
independent oracle. The controller checks fresh ownership, complete unchanged
input state, surviving output lifetimes and full reclamation. Complete native
wire and Owner evidence are retained. The replay uses a separate wire decoder
and the same semantic case checker; it is not another numerical oracle.

Separate controls require 120 refusal transactions, 20 retained-view calls,
four real allocation failures under an observed 24 MiB address-space limit,
and four smaller successful allocations in the same processes. Malformed
actions include 2, 3 and 4: the new ReLU protocol accepts action 1 only.

## Retained build and control results

Two fresh complete native compilations passed the unchanged cold-pair reader:
32 objects per build, 103 byte-identical files and 33 separate compiler/linker
process records. Both produced the exact 6,709,248-byte ELF with SHA-256
`6ebc9fa6aa4b6131185633f4414dc7b21192ec9f814c0a7ffa9c8981de8be61e`.

All 120 refusal transactions, 20 retained-view calls, four actual allocation
failures and four same-process recovery calls passed on the new image. The
separate wire decoder consumed every retained control byte: 324 frames and
348 complete Owner observations across eight native children.

The compact results are in `reports/`, including
`partial-qualification.json`. Full original build trees, wire streams and
Owner CAS data are preserved separately; the compact reports do not contain
those raw bytes. The actual Torch reference, full native matrix and its replay
remain pending. These finite build and control results do not stand in for
that comparison or for full PyTorch closure.

## Execution

Use two new cold builds from the production builder and the fixed verified
private Torch installation. Each output path below must be new.

```sh
/absolute/private-prefix/bin/python3.12 -I -B tests/rankn_relu_v1/reference.py \
  --wheel /absolute/private-prefix/pytorch-reference-wheel.whl \
  --lock /absolute/private-prefix/strict-oracle.lock \
  --copied-manifest /absolute/private-prefix-copy-manifest.json \
  --output /absolute/new/reference

python3 -I -S -B tests/rankn_relu_v1/native.py \
  --binary /absolute/new/cold1/native/heptatorch \
  --build-report /absolute/new/cold1/native/build.json \
  --reference /absolute/new/reference --output /absolute/new/matrix

python3 -I -S -B tests/rankn_relu_v1/replay.py \
  --execution /absolute/new/matrix --reference /absolute/new/reference \
  --build-report /absolute/new/cold1/native/build.json \
  --output /absolute/new/matrix-replay.json

python3 -I -S -B tests/rankn_relu_v1/controls.py \
  --binary /absolute/new/cold1/native/heptatorch \
  --build-report /absolute/new/cold1/native/build.json \
  --output /absolute/new/controls

python3 -I -S -B tests/rankn_relu_v1/controls.py \
  --replay /absolute/new/controls \
  --build-report /absolute/new/cold1/native/build.json \
  --output /absolute/new/controls-replay.json
```

`check_build.check_cold_pair(first_report, second_report)` applies the unchanged
full cold-pair reader. A copied first build is not a second compilation.

The initial local build's raw receipts became unavailable after an execution
environment replacement. No numerical or control qualification is claimed for
those lost outputs. Fresh retained results must establish this candidate's
qualification; original35, other operators and full-PyTorch closure remain
separate requirements.

