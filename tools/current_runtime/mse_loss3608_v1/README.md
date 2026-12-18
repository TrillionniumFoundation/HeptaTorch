# Public CPU F32 MSE source

This HIA source adds a public mean-squared-error route on opcode60121. The eight-word record is `60121, 1, 1, input_handle, target_handle, reduction, 0, 0`; reduction0 is none,1 is mean and2 is sum. Input and target are ordinary public CPU F32 handles. Tensor publication, result ownership, metadata emission, reduction validation and ordinary errors use the inherited public machinery.

The computation subtracts input and target, multiplies that difference by itself, and optionally performs all-element sum or mean. Local scalar subtraction and multiplication use the existing exact exceptional-value arithmetic; reduction uses the corrected L1 reducer. The original subtract/multiply/reduction graph records remain active, including inherited broadcasting. This is an implementation awaiting native and numerical qualification.

The complete parent is the corrected 3,602-function L1 source, 11,625,678 bytes / SHA256 7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00. The actual source admission emitted 3,608 functions, 11,638,206 bytes / SHA256 99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b.

Six complete functions are appended; the outer command dispatcher is replaced and preserved in full as its predecessor. Every other 3,601 parent body is byte-identical. Five whole helper transformations are inverted back to their exact original L1 bodies. The full parent byte inverse, original dense parser, call ABI/DAG, every SSA body and three source rejection controls pass. The maximum SSA slot remains1,504 within the original2,047 ceiling.

```sh
python3 -I -S -B tools/current_runtime/mse_loss3608_v1/compose.py \\
  --parent /absolute/path/to/corrected-l1-source/aggregate.hepta \\
  --output /absolute/path/to/fresh-mse-source
```

The fixed official Loss.cpp and license are retained under `official/`. The whole implementation inventory and all original checker identities are locked. The actual source-only report is under `evidence/actual-Primary-source-v1/`. No native execution, PyTorch numerical parity, inherited test qualification or full rewrite closure is asserted by this source result.
