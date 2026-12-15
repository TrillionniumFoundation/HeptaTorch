# Complete raw replay of the new 2096 native capture

Actual result: **PASS_CURRENT_FULL44_RAW_CAPTURE_REPLAY**.

The separate gate replayed every raw record under
`build/recovery2077-c5cb/native2096-regression-v1/`:

| Complete predicate population | Count |
| --- | ---: |
| Children and complete gate replays | 44 |
| Request/response frames | 736 |
| Owner observations | 2,554 |
| Distinct Owner objects summed over children | 734 |
| Physical snapshots decoded and audited again | 688 |
| Rollback Owner bytes compared | 32,155,104 |
| Complete inputs, including two frozen source files | 1,045 |

Every recorded request, response, transport status, process identity, event
order, compressed Owner, decompressed Owner body, numerical comparison,
alias/lifetime condition, rollback, all eight Owner tables, and the exact
capture file population was checked. All 180 inputs frozen by the original
current native run and all 120 current native build artifacts were rechecked.

## Preserve the original predicates

The upstream `native/replay.py` is unchanged, SHA256
`d230aee90d09f3e7058b5aaae45a54384a1c5f45d3870e1af9831b6b72234daa`.

The wrapper derives its in-memory reader through three exact, counted edits:
current image/reference selection, the current report binding check, and
the source identity in the returned scope. Every edit has a complete inverse
that reconstructs the whole original source file.

Only `read_all` changes. Its entire case-selection, replay, raw-event,
compressed/decompressed Owner, physical-table, count, and final file-population
region is byte-identical to the original. The `frames`, `ReplaySession`,
`relative_file`, and `main` declarations are also byte-identical.
The receipt includes the exact edits and inverse proof.

The selected source SHA256 is
`b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54`;
the selected ELF SHA256 is
`d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4`.
These are the actual 2096 image from the preceding native run.

## Reproduce

```sh
python3 -I -S -B tests/typed_chain2077_recovery_v1/replay_current.py \
  --profile layout2096 \
  --build build/layout2096-persistent-v2/native \
  --native build/recovery2077-c5cb/native2096-regression-v1 \
  --native-report-sha256 92ea949d54afc223c46d25294c402225487569dbbde6c179dde69d6597efc0dc \
  --output build/current-2096-chain44-pure
```

The output must be a new directory. The supplied native-report hash must
match the whole selected report. Source/ELF pins remain explicit.

`local-2096-replay-receipt.json` summarizes this actual execution.
The complete new report is
`build/recovery2077-c5cb/pure2096-regression-v1/report.json`, 633,085 bytes,
SHA256 `861512abf773f5b617ab92ee16f8c0c81c1f5e2eccaee697afdd397501c527de`.

The earlier native report and receipt remain unchanged.
Their `pure_capture_replay_executed=false` describes the earlier point in time.
This subsequent replay has its own actual receipt with
`pure_capture_replay_executed=true`.

The replay launches no native or Torch child. It replays the newly executed
native records against unchanged historical Torch observations. It does not
repeat private installation custody, transfer historical native qualification,
expand the bounded AD domain, or establish a full PyTorch rewrite.
