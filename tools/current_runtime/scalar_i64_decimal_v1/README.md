# HIA decimal int64 scalars and fill on scalar1893

This separate HIA successor closes the integer conversion boundary that an encoded destination word cannot represent: positive `9223372036854775808` must refuse, while negative `-9223372036854775808` is a valid int64 value. The runtime receives original decimal bytes and performs validation, range checking, conversion, and the subsequent int64 fill entirely in HIA.

Two independent cold builds passed. All **112 native products**, including all objects, linker request, executable, and native tools, are byte-identical. Each build compiled 35 units and ran one linker; no objects were reused.

- Complete source: **1,893 functions**, 5,954,625 bytes, SHA256 `46e8c8a0ae3169ee181ce7ee6c26c910e11e1f8f91af94076efa47c80b76c360`.
- Native executable: 7,376,896 bytes, SHA256 `36fa20d5b1f1a3bc883bfebee66c4b2b887c8804cfa03fcf81cc3b968e38ce43`.
- The frozen clone1888 source remains separate. Its 1,887 non-dispatch functions are unchanged. Its complete dispatcher survives as the fallback; only new opcode 203 is intercepted. Removing the five new functions and reversing the exact dispatcher substitution reproduces every byte of the complete parent.

## Actual qualification

The native matrix and independent complete physical replay pass:

| Gate | Actual result |
| --- | ---: |
| Valid decimal integer parses against an independent arbitrary-precision integer oracle | 13,206 |
| Invalid or overflowing decimal refusals | 272 |
| Malformed request refusals | 12 |
| Late overflow transaction rollback / stale handle / wrong dtype | 1 / 1 / 1 |
| Original fill cases / complete original denominator | 44 / 48 |
| Original fill calls | 108 |
| Original decimal int64 fill calls through new HIA route | 19 |
| Full seventeen-field original snapshots | 1,480 |
| Complete wire frames / whole Owner observations | 1,516 / 2,302 |
| Actual native child sessions | 45 |
| Complete Owner manifests / compressed blocks consumed by replay | 404 / 565 |

The 19 new-route calls comprise all 18 successful original int64 integer fills, including both signed endpoints, repeated fills, rank 0/4/5/64, overlapping layouts and empty inputs, plus the original positive-overflow refusal in case 42. The input bytes come from each original scalar text; no observed output or host-converted destination word is an input to the new route.

The existing 43-case gate retains its complete numerical, alias, Version, control-clone, geometry, release, stale-handle, and Owner predicates. A declared transport adapter sends original int64 integer inputs through opcode 203. Other dtype and non-integer scalar cases retain their original encoded-word route and scope.

Original case 42 now executes its complete original construction, before/after snapshots, aliases, independent control, version checks, four-object release order, and stale-handle refusals. Five explicit, reversible source substitutions admit that one record and its original decimal payload/refusal; the full original observation and lifetime predicates remain. `reports/original42-admission.json` contains the entire before/after function and inverse.

The added transaction control first performs a valid fill and then encounters scalar overflow in the same transaction. The entire committed Owner, original data and Version remain unchanged. Successful parse operations preserve all Owner bytes; the outer transaction may replace its backing Owner pointer, which is not a Tensor or Storage identity.

The first small smoke harness incorrectly required that outer backing pointer to remain identical after a successful transaction. The observed Owner bytes were identical. That harness failure and its original raw frames are retained; its child terminal receipt was not collected, so it is not qualification evidence. No production HIA changed. The subsequent full matrix and replay, including explicit clean native child termination, passed twice; the second run adds the three transaction/dtype/lifetime controls.

## Protocol

Each request uses the existing 64-byte command record, followed by payload bytes outside the entire command table.

| Word | Parse action | Fill action |
| --- | --- | --- |
| 0 | 203 | 203 |
| 1 | protocol version 1 | protocol version 1 |
| 2 | action 1 | action 2 |
| 3 | zero | input Tensor handle |
| 4 | decimal payload offset | decimal payload offset |
| 5 | decimal payload byte length | decimal payload byte length |
| 6–7 | zero | zero |

The accepted canonical grammar is `0|-?[1-9][0-9]*`, with value in `[-2^63, 2^63-1]`. Leading zeros, `-0`, plus signs, whitespace, Unicode digits, embedded NULs, malformed spans and values outside that interval refuse with status 7. Offsets and lengths are checked before reading bytes; multiplication occurs only after the quotient/remainder range check. A canonical in-range decimal needs at most 20 bytes.

Parse returns the int64 two's-complement word as scalar data. Fill requires an int64 Tensor and returns scalar acknowledgment 1. It retains the existing rank-N fill admission, complete geometry handling, shared Version update, and transaction rollback. It creates or retains no Tensor handle. It does not implement a Python object binding or Python exception text.

## Remaining scope

Cases 36–39 still require five-dimensional Half/BF16 differentiable views and remain HOLD. Full autograd, arbitrary Python scalar objects, mixed-dtype conversion, complete PyTorch declarations, and whole-runtime qualification remain incomplete. The parent numerical acceptance is not transferred to this new ELF. This image is qualified only for the actual gates above; the frozen1888 image continues its separate broader regressions.

The fixed historical Torch fill reference is reused with its complete retained custody and numerical records; no new Torch reference collection is claimed here. Python orchestrates builds and tests. Runtime decimal conversion and tensor mutation execute in the native HIA image.

## Reproduction

Use fresh directories and the recorded fixed HIA tools:

```sh
python3 -I -S -B tools/current_runtime/scalar_i64_decimal_v1/build.py \
  --parent PARENT1888/runtime.hepta \
  --compiler PARENT1888/toolchain/stack-module-compiler \
  --linker PARENT1888/toolchain/stack-linker-session \
  --output builds/scalar1893-new

python3 -I -S -B tests/rankn_clone_fill_v1/reference.py prepare \
  --output builds/scalar1893-reference

python3 -I -S -B tests/scalar_i64_decimal_v1/matrix.py \
  --binary builds/scalar1893-new/native/heptatorch \
  --build-report builds/scalar1893-new/native/build.json \
  --reference builds/scalar1893-reference \
  --output builds/scalar1893-matrix
```

The matrix checks the entire actual build, reproduces the complete source inverse, executes every stated case, and replays every raw wire frame and whole Owner observation. It requires the fixed repository helpers; the independent historical reference replay also requires Node.
