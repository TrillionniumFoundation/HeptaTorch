# Common triangular forward, autograd, indices and training source

This composition joins the frozen 2314-function triangular autograd source
and the frozen 2313-function triangular coordinate source over their exact
2305-function common parent. It produces a 2322-function HIA source. The
full source SHA-256 is
`c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e`.

The complete autograd source is recovered byte for byte by the checked inverse,
and a second full inverse recovers the original common2305 source. Every AD
parent function except the outer command router remains unchanged. Every
coordinate kernel and every transitive dependency of those kernels remains
byte-identical. The index outer router selects opcode60012, then retains the
entire original AD router as its fallback. The original forward60010 and
training entries remain in that native routing chain.

| Entry | Declared native contract |
| --- | --- |
| 60010 | Six-dtype triangular forward, ranks 2 through 64 |
| 60011 | F32 triangular nodes integrated into the existing first-order graph, ranks 2 through 4 |
| 60012 | CPU Int64 row-then-column triangular coordinate generation |
| Inherited entries | Exact common2305 captured/owned/functional training and earlier operations |

The source composer invokes both pinned complete original composers and checks
their exact source hashes. No external runtime dependency is added. Source
inversion records implementation preservation; numerical and lifetime execution
must run separately on the resulting combined executable.

## Reproducible native build

```sh
python3 -I -S -B tools/current_runtime/triangle_integrated_v1/build.py \
  --parent COMPLETE_COMMON2305_SOURCE \
  --compiler PINNED_NATIVE_COMPILER \
  --linker-image16 PINNED_IMAGE16_LINKER \
  --output FRESH_OUTPUT
```

Omit `--parent` and supply the pinned `--linker` to reconstruct the complete
historical common parent. The build coordinator is derived from the exact
original index paired builder by an enumerated, reversible edit list. Its
complete process helpers, paired compile/link sequence, complete product
inventory and final input rechecks are unchanged. Every source, object,
copied tool, link request and native image from the two cold builds must match.

```sh
python3 -I -S -B tools/current_runtime/triangle_integrated_v1/recheck.py \
  --build-report FRESH_OUTPUT/report.json \
  --native-sha256 EXPECTED_COMPLETE_NATIVE_SHA256 \
  --output NEW_RECHECK_REPORT
```

The reader requires the explicit expected executable identity, regenerates
the fixed complete source, and rechecks every original process stream and
paired artifact. Its complete original reader is retained by a checked inverse.
When the parent was reconstructed, the full original common-parent reader also
runs without executing HIA or Torch.

This package records source composition and reproducible build machinery.
It transfers no qualification from either parent image. Current execution
results belong in their separately bound reports; the default runtime and
whole-PyTorch acceptance are unchanged.
