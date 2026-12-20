# Four native binary functional entries

This increment exports `add`, `sub`, `mul` and `div` through the existing
owned Tensor protocol. The Python functions validate the operands and dispatch
to native Tensor operators; all arithmetic and differentiation run in HIA.
The existing eight shape, nine basic and six reduction/metadata/detach exports
and their implementation bytes are retained.

The frozen finite matrix covers float32 and float64, four operators, equal
shapes, real scalar operands, transposed inputs and broadcasting, including
input, second-operand and retained-output gradients. Its 32 cases move from
21 passes on the old 7cf5 image to 32 passes on the 07fa image. ROOT executed the
fully merged bindings on the new image in 44 clean sessions / 1,240 frames.
The authoritative job is `1a2951126b1-d253-aad`.

| Comparison | Observed result |
|---|---|
| Real numeric cases against fixed actual Torch 2.15.0+cpu | 32/32 |
| Values, gradients, layout, flags and offsets | 1,568 checks, zero differences |
| Whole numeric tensor byte strings | 120/120 equal, 664 elements |
| Shared argument TypeError cases | 8 |
| Complex scalar promotion | Four open differences |
| Old and new recorded transport replay | 88 sessions, all 2,171 frames |

The original twelve-control fixture is preserved unchanged. Actual Torch
returns complex64 tensors for four real-Tensor/complex-scalar calls where the
current HeptaTorch frontend raises TypeError. Those four full observations
remain in the archive and are reported as open complex promotion work.
The reference's historical FAIL status records this fixture mismatch; its
32 real numeric cases all passed. No failed record is converted to a pass.

## Verify the complete records

```sh
python -I -S -B tools/current_runtime/functional_binary_v1/merged07fa_v1/verify.py --output /tmp/heptatorch-binary-review
```

Use a fresh output directory. The reader restores all 772 archived files
(4,316,176 bytes), including the complete original 363-file baseline and the
merged execution records. It verifies the nested 346-file H archive, complete
H receipts and streams, all thirteen execution inputs, source inverses,
the unchanged real-numeric comparator, both complete transport histories,
and every original case assertion. Restoration creates new physical files;
historical physical identities remain historical.

The image is
`07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003`,
from source
`108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e`.
Complete native source/cold products belong to the separate implementation
packet. This frontend archive pins external native images and selected Torch
installation files; it does not contain their complete installed distributions.
Its portable reader replays recorded operations without executing native code
or importing Torch.

The declared frontend contract here is the default two-operand real operation.
Alpha/out/rounding-mode overloads, complex promotion, wider dtype/device support
and unrestricted shape/lifetime domains remain separate obligations.
Source33, original35, default-runtime promotion and the full PyTorch rewrite
remain unqualified.

The first portable-reader attempt requested a separate mode key absent from the original binary-runner snapshot schema. Its complete source, manifest and failed process streams are preserved in history/input-mode-v1. The corrected reader derives permissions from the original full stat tuple and still requires exact equality to the H archive physical record. Successful producer reader evidence includes its checked manifest and complete terminal streams.
