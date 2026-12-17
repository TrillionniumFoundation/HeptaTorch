# Captured original inputs for the common2671 gates

This capsule retains **42 complete ordinary files / 16,081,108 original bytes**: the exact donor2547 HIA source, all 32 original logical-not reference files, and all nine original classification reference files. No reference row, process argv, interpreter field, source file or numerical expectation is changed.

`payload.tar.xz` is 2,309,444 bytes, SHA256 `894b5c32d73b81be4a0cf93eb93a73c2fa9097d14e4e78e9257ea926bc243073`. Its complete 16,117,760-byte tar has SHA256 `95855b88ad23f7762cb0c97db10bad72c7b236ca063a59f241b815d02ef5486a`. `capsule-manifest.json` is 15,652 bytes, SHA256 `598aa12181721075cf8d10f3d0c3f25adc80cd03cbe8154aa50d6d316dd6acd5`.

The source donor has SHA256 `021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb`. The original references were captured from actual Torch2.15.0+cpu with its original loaded-library identity and execution environment. This packaging performs no Torch or native numerical execution and adds no numerical qualification.

```sh
python3.12 -I -S -B artifacts/current_runtime/common2671_gate_inputs_v1/restore.py \
  --output ../restored-common2671-gate-inputs
```

Restoration requires a fresh directory. It validates the fixed complete manifest, XZ payload and tar, rejects duplicate/extra members or changed modes/bytes, reads single-stream XZ EOF and all tar padding, writes every original file with its original mode, and independently rechecks the entire restored tree. `verify_restored()` also requires the exact current output root and complete restoration receipt.

The original collector's old absolute paths remain literal historical evidence. The CI path mapper validates the actual capture-time path relation and current full capsule mapping; it does not create fake historical paths or rewrite original receipts. `capture-readback.json` records the completed original full readback and before/after input comparison. `capture.py` is retained as the exact packaging producer.
