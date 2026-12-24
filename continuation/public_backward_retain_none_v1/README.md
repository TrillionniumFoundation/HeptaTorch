# Public backward retain_graph=None

This isolated client successor closes a specific pre-native API rejection. The original Tensor.backward called the strict bool validator on retain_graph before issuing any HIA command. Explicit None therefore raised TypeError. The fixed PyTorch source at 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 normalizes None to create_graph. This client still rejects create_graph=True, so the new accepted None follows exactly the existing False path.

## Production change

The complete baseline is the published dtype-to client14 (a201dee96630bafe1975b46aaa909460bbdc371b Tensor). Two exact literals change only the default signature and None normalization. All other Tensor bytes and thirteen other client files remain identical. Original False/True validation, explicit gradient handling, opcode57/58 selection, Saved checks, warning handling, graph release, and all HIA functions remain unchanged. This candidate does not edit the source files belonging to Bool clone, opcode147, or dtype.to.

## Executable SOURCE gate

Run isolated CPython3.12:

python3.12 -I -S -B continuation/public_backward_retain_none_v1/apply_client.py --repository ABSOLUTE_CHECKOUT --input ABSOLUTE_CHECKOUT/continuation/public_backward_retain_none_v1/input.json --input-sha256 147308ab4069f2f203dc6f3eff2cae318dbcc4f6fa6c4b7bc7261f1e5841b058 --output FRESH_EXTERNAL_OUTPUT

The complete input binds22 files/20 Python files. It whole-reads every input, imports all14 canonical client modules with the unchanged exact alias validator, derives the complete before/after Tensor in both directions, and executes the actual backward method with explicitly synthetic boundary objects. Every emitted request uses the unchanged actual encoder and is independently checked as a complete96-byte packet.

Each original and successor population has108 observations:32 routing cases,16 higher-order refusals,28 invalid-retain refusals,32 invalid-create refusals. Exactly96 non-None observations remain equal. Eight None calls newly reach the correct57/58 command and four None-plus-create_graph=True cases reach the unchanged higher-order refusal. The complete original12 None counterexamples are retained. Five modified-source mutants are actually imported and must be rejected by the complete gate.

On success the output contains the whole14 client files and REPORT.json. The producer immediately runs the complete stopped SOURCE reader, which independently recomputes the full derivation/controls and whole-reads all emitted files. Failures retain the complete exception and traceback. No SOURCE test computes a gradient or starts HIA/Torch.

## Qualification boundary

The hosted construction review validates complete bytes and interfaces only. Actual CPython execution is pending publication. Real fixed-wheel Torch and native public Tensor backward lifecycle comparison is a separate caller under development; no backward numeric or full PyTorch qualification is granted by this SOURCE package.
