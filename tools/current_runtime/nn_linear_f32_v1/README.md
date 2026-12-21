# Native F32 Linear and functional.linear

This package implements a bounded CPU/F32 `nn.Linear` using native parameter
allocation, native uniform random initialization, forward computation, and
backward computation. The Python layer registers parameters and sends commands;
it does not compute tensor values or gradients.

The final unchanged 42-case PyTorch comparison passes all 6,202 comparison
nodes, including exact initialization, forward/gradient words, gradient layout,
version, repeated backward, releases, and parameter reset behavior. Two separate
F64 diagnostics still fail and remain explicitly outside this F32 result.

## Reproduce from this checkout

Run the source reconstruction and complete recorded-data verification:

```sh
python3 -I -S -B tools/current_runtime/nn_linear_f32_v1/run.py \
  --output /tmp/heptatorch-linear-check
```

This command needs Python's standard library. It restores every selected
original with complete bytes and modes, rebuilds all 31 source units from the
fixed component/DAG basis, executes the original source checker and unchanged
14 limits, verifies whole function and client inverses, and replays all saved
requests/responses through the original client parser and the frozen observers.
It does not execute a native program or import Torch by default.

On the supported Linux x86-64 environment, build a new native image using the
included fixed compiler/linker and execute the original 42+2 population:

```sh
python3 -I -S -B tools/current_runtime/nn_linear_f32_v1/run.py \
  --output /tmp/heptatorch-linear-cold --cold --native
```

`--cold` invokes the original builder for all 31 units and the linker, then
independently reads all 66 products and reconstructs the complete link request.
No objects are reused. `--native` creates a new actual profile and runs the same
fixed ordinary population against the exact resulting image. Neither option
recaptures Torch. Alternatively, `--native --image PATH` accepts the exact final
image inside a complete corresponding build directory containing `build.json`,
`runtime.hepta`, and `manifest.json`.

The restored client is under
`OUTPUT/originals/work/candidate-v3/bindings/python`. The fresh image, when built,
is `OUTPUT/cold/native/heptatorch`. The explicit-session API is:

```python
with heptatorch.TensorSession(native_path) as session:
    layer = heptatorch.nn.Linear(3, 2, session=session)
    x = session.tensor([[1.0, 2.0, 3.0]], requires_grad=True)
    y = layer(x)
```

The supported constructor has `bias`, `device=None/"cpu"`, `dtype=None/float32`,
and the required `session`. Parameters use the existing native initialization
bound: each dimension at most 262,144 and at most 1,000,000 elements. Functional
`heptatorch.nn.functional.linear(input, weight, bias=None)` sends the existing
native Linear command in the input's session. F64, other devices, broader
factory options, and unrestricted subclasses are separate work.

## Native corrections

Four complete HIA bodies change from the frozen component/DAG basis:

- Matrix-gradient incoming layout follows the fixed upstream matrix-product
  stride rules, including zero-sized dimensions.
- The matching noncontiguous incoming-storage reservation happens before
  backward; existing failures and multiple-contribution rules remain.
- A matrix product with one contribution per right-parent gradient element
  preserves that product's raw first value, including negative zero.
- Contiguous rank-one Linear with bias uses a real `view(1,K) → matmul →
  broadcast add → view(O)` graph. Bias backward therefore performs the actual
  reduction used by the upstream flatten/addmm path.

The original general `gradient_accumulate` and
`history_accumulate_source` bodies are unchanged. Nothing rewrites observed
versions, removes expected values, clears sticky errors, or normalizes zero.
`review/F32_LINEAR_FINAL_V5.md` inside the capsule explains the source evidence.
The complete pinned upstream sources and their LICENSE are retained.

Final projected source: `12,227,040` bytes,
`0bbd358364a455984d73e8300c478c696668fd368a6cc52eabf7ec93ce9d10fe`.
Final image: `14,155,776` bytes,
`b35e31bdbf4565daacf25f12adac6951fb312128dd7a211892f782df4878867b`.
There are 3,804 projected functions, 31 units, and 32,247 external calls. All
3,800 unmodified function bodies and all original 14 limits remain exact.

## Preserved evidence and limits

The recorded-data entry consumes 278 native sessions and 18,911 frames:
264 sessions from six original Linear populations, and 14 sessions from the
unchanged module-assignment and parameter-container regressions. The latter
also cover 177 ordinary API cases and 15,644 exact comparison nodes. Initial
Linear results of 25/42, 26/42, 41/42, 25/42, and 41/42 are replayed as real
failures; only the final population is 42/42. The original single Torch capture,
complete process receipts, original fixtures, and raw frames are preserved.

This compact increment embeds the complete source basis, fixed toolchain,
client, finite captures, failure records, comparison code, and independent
build-product readback report. The large historical cold object directories
are separately sealed; their full manifests, archive hashes, and readback
receipts are retained here, but their object archives are not represented as
embedded. The public cold option generates and checks fresh complete products.

The Python delta adds Linear while all 12 existing classes keep the same AST.
Only `nn.py` and `_functional.py` are activation targets. Other current bindings,
including later fill/component changes, must be preserved when integrating.

No source33, original35, arbitrary-owner, default-runtime, complete installed
Torch-distribution, or full-PyTorch-rewrite qualification is granted. Recovery
creates new physical files; old inode/device identities are recorded history.
