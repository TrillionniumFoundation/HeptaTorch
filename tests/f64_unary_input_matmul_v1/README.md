# Unary-input matmul observations

`cases.json` fixes 44 cases before execution. `reference.py` runs the actual
pinned PyTorch process after importing the unchanged original provenance oracle.
The import's temporary arguments and the real process arguments are both
recorded. No native executable is run in that process.

`native.py` launches the exact new native image with the unchanged original wire,
memory, Owner observer, and lifetime modules from
`tests/f64_clone_input_matmul54_native_v1`. The isolated native observer imports
no Torch. Every successful public tensor and gradient snapshot is compared to
the reference, including all logical/storage bits, layouts, Versions, and
gradient object identity across repeated backwards and clearing.

The 32 ordinary cases and four valid unsaved-tensor mutations have exact observed
equality. The other eight cases test native status 6 for saved-Version mismatch
and status 5 for consumed backward state. Those public packets must preserve the
complete Owner. The actual PyTorch post-error retained-gradient effects differ
from that transaction boundary and are explicitly recorded in
`pytorch_error_state_differences`. They are not counted as exact PyTorch equality.
The native report's `pytorch_error_side_effects_matched` is false.

```sh
ATEN_CPU_CAPABILITY=avx2 /path/to/fixed-reference/python -B \
  tests/f64_unary_input_matmul_v1/reference.py \
  --oracle-repo /path/to/original-oracle-repository --output /path/to/reference

python3 -I -S -B tests/f64_unary_input_matmul_v1/native.py \
  --build /path/to/native2850 --reference /path/to/reference/reference.json \
  --support tests/f64_clone_input_matmul54_native_v1 --output /path/to/native44

python3 -I -S -B tests/f64_unary_input_matmul_v1/regression.py \
  --build /path/to/native2850 --support tests/f64_clone_input_matmul54_native_v1 \
  --output /path/to/original54
```

`regression.py` verifies the entire original 54-case source and invokes its
unchanged test functions. The original candidate-image identity check is replaced
by an explicit check for this complete source, ELF, function count, and real
build report before those functions run. No numerical, graph, rollback, or
lifetime assertion is modified. The original integer oracle does not establish
the sign of zero or gradient Versions.

Observed results for the exact standalone image are 36 successful equality cases,
eight atomic refusal cases with a documented PyTorch error-side-effect gap,
and 54 original regression cases. All raw transport frames and compressed complete
Owner observations are retained in the development run directories. Earlier
observer mistakes and the initial retained-Version implementation failure are
kept separately; they are not rewritten as passing executions.
