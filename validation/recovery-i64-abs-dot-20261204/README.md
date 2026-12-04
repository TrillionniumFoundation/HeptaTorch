# Native signed Int64 abs

Wire `3/26` now handles Int64 on the scoped sign/frac image. Magnitude is
computed without floating-point conversion. As in the pinned PyTorch
CPU oracle, `INT64_MIN` retains its original word. Scalar, empty,
nonzero-offset, dense permuted, gapped and overlapping inputs yield
independent output storage. The Int64 sign, Bool and float routes
remain in the original image. No default-runtime or full-declaration
credit is claimed.

The native source review reverses the single changed dispatch edge
and removes its new blocks, recovering every byte of the exact #134
predecessor. Two matching 16-unit cold builds produce ELF
`61b04b7a21d30b65634725674fc83f53775236037c7d5ba99888fb71d3cde9ba`.

The additional paired observer exercises 96 seeded layouts against both
that ELF and the original #134 ELF. It requires byte-exact refusal on
#134 and independent storage, matching layout, raw physical/logical
words and valid output after source release on the new image.

```sh
"$ORACLE_PYTHON" -I -B validation/recovery-i64-abs-dot-20261204/replay.py \
  . "$I64_SIGN_PREDECESSOR_ELF" "$I64_ABS_ELF" "$INSTALL_REPORT" "$OUTPUT"
```

The sign/frac recovery additionally covers 79 registered Int64 abs cases
and forces a real allocation refusal in an overlapping rank-two view.
That same request must succeed after the original limit is restored.
