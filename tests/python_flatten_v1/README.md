# Tensor.flatten API increment

`Tensor.flatten(start_dim=0, end_dim=-1)` collapses an inclusive dimension range through existing native reshape. Python calculates only shape metadata; Tensor values, allocation, alias/copy decisions and gradients remain in HIA.

The20-line method follows [the pinned upstream flatten implementation](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TensorShape.cpp) at line4105 (file Git blob `99e06c707bca016f1989af21f5cec0a4b380c9a2`): normalize negative dimensions; reject reversed ranges; reshape scalars to one element; return the same object for a single existing axis; explicitly multiply selected sizes before native reshape. That explicit product preserves `(0,1,3,0).flatten(1,2) == shape(0,3,0)` without ambiguous `-1` inference.

Arguments reuse the existing `_integer`/`operator.index` and `_axis` conventions. Bool and `__int__`-only values remain rejected. Existing native reshape/autograd/resource bounds apply, including rank-at-most4 output validation for nontrivial reshapes. The rank64 test covers only same-axis object identity. This is a finite frontend increment, not complete `aten::flatten` qualification.

## Actual verification

| Check | Result | Scope |
| --- | --- | --- |
| `check_api.py` |25/25 PASS; exit0; empty stderr |Pure shape-routing fixtures, scalar/identity/empty shapes, integer protocols, dimensions/errors, released wrappers |
| Unchanged `tests/native_python_session_v1/check_transport.py` |PASS42 packets,13 caller refusals,9 private-process controls and atomic refusal-record check; exit0; empty stderr |Existing transport regression, no HIA arithmetic |
| New `run_native.py` |45 PASS /1 FAIL of46; exit1; empty stderr |Actual866b image; F64 tracked-leaf reshape is the retained failure |
| Existing shape68 suite |68/68 PASS; exit0; empty stderr |Unchanged suite on the same866b image;1,634 complete frames |
| Fixed Torch comparison |**Not executed** |No numerical interoperability or strict reference result |

The API fixtures use a shape-routing probe, not native Tensor execution. Private transport workers are not HIA. No original35 or full-contract qualification is changed. The earlier23-case API report and initial transport failure are retained separately. That transport failure was an extra trailing newline in a local frozen-fixture copy; exact Git blob bytes passed without changes to the test or its expected hash.

Complete successful controller requests, stdout/stderr, terminal records, reports, transport traces and available executed sources are retained under `evidence/`; `evidence-manifest.json` binds every included byte and mode. Original paths in reports retain actual execution locations. The first-attempt tool receipts are exact copies of available tool responses; restoration of old source bytes is checked against their original report hashes.

## Reproduce

Use new output paths from the repository root:

```sh
python3 -I -S -B tests/python_flatten_v1/check_api.py --output /absolute/new/flatten-api.json
python3 -I -S -B tests/native_python_session_v1/check_transport.py --output /absolute/new/transport
```

With a verified native image and matching build receipt:

```sh
python3 -I -S -B tests/python_flatten_v1/execute.py --binary /absolute/verified/heptatorch --sha256 ACTUAL_EXECUTABLE_SHA256 --output /absolute/new/flatten-native
python3 -I -S -B tests/python_shape_views_v1/execute.py --binary /absolute/verified/heptatorch --sha256 ACTUAL_EXECUTABLE_SHA256 --output /absolute/new/shape68
```

`execute.py` is byte-identical to the existing shape-suite supervisor and preserves its1,200-second limit and complete streams. The46 new cases cover four dtypes, partial/negative/scalar/empty dimensions, identity, offset/step2/zero-stride aliases, transpose copies, special floating bits, lifetime, F32/F64 gradients and repeated backward. Their expectations are explicit values and coordinate derivatives; the runner imports no Torch. The original F64 failure remains a required case; it is not removed or reclassified.

Root subsequently found the exact3951 executable in the restored Primary archive. The new input-copy receipt reads and binds the complete48,246-byte build receipt, all37 recorded source/tool inputs, and the13,795,328-byte866b executable; copies have independent physical identities and preserve bytes/modes. This is restored build input, not a new cold build.

Fresh flatten execution took3.985706619 seconds and retained698 frames across46 attempted sessions. Its45 successful cases cover695 frames; the failed F64 case retains its three frames and an aborted native process (-15), not a clean-exit claim. The unchanged shape68 run took7.509624257 seconds, retained1,634 frames, and closed all68 native processes cleanly. Every complete stream and executed source is in the native archive.

Three further sessions compared new flatten, new reshape(6), and exact original-binding reshape(6) on the same tracked F64 leaf. All return native status7 before backward. Caught refusals preserve metadata/data, pass object audit and close cleanly (28 frames total). This demonstrates an existing native reshape limitation; it does not turn the original failing numerical case into a PASS. The46-case test remains unchanged and continues to require the correct F64 behavior. No HIA source was changed to hide or bypass the refusal.

Torch interoperability remains unexecuted. Source33, original35 and full-contract flags remain unchanged. `complete-native-originals-v1/` includes the entire copied input population and every new native execution record; its standalone restorer verifies every member byte and mode.

Restore all native originals without executing them:

```sh
python3 -I -S -B tests/python_flatten_v1/restore_native.py --output /absolute/new/flatten-originals
```
