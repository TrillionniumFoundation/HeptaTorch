# Complete overlapping-leaf clone reference

The fixed **300-case actual Torch reference and its complete pure readback pass**. The new2711 native image has not yet been compiled or numerically qualified by this receipt. The existing2699 failures remain failures. The17 previously published source and initial-probe files retain their original bytes.

## Actual population

The collector performs300 literal `Tensor.clone` calls and1,200 literal explicit-seed `backward` calls. It covers every rank5 through64, both preserve and contiguous clone formats, zero-stride and positive-stride overlaps, permuted and gapped overlaps, and12 fixtures at the exact256-element cap. Four backward calls per case include a gradient clear between the second and third. The actual gradient Version sequence is `[0,1,0,1]` in all300 cases. No backward warning occurred; the complete original warning observer remains enabled.

The frozen case digest is `31173250b5242be8d7653a8b89c6b455b757139704e3134f6ebb5db6eca367dd`. No clone values, gradients, strides, or expected bits are calculated by the case generator. The original `rankn_clone_autograd_v1/reference.py::observe` executes unchanged.

Preserve-format clone geometry and accumulated leaf-gradient geometry must remain distinct. Six actual preserve-format cases produce different clone and gradient strides. For example, shape `[1,1,2,3,4]` with source strides `[13,0,1,0,2]` produces clone strides `[24,24,1,2,6]` and gradient strides `[24,24,12,4,1]`. The complete literal geometries are retained in [the reference receipt](evidence/reference300-low-memory-v1.json).

## Reference identity and resources

The actual interpreter is the fixed CPU Torch2.15.0 build at git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 and one intra/inter-op thread. The collector holds the existing exclusive oracle lock. It completely reads the209,530,490-byte official wheel and12,567 immutable installed files totaling751,277,549 bytes both before and after the calls. The original installed RECORD and loaded mappings are independently checked. The separate eleven-predicate snapshot-pool custody profile is not claimed.

The actual successful run uses the explicitly named `clone-overlap-reference-low-memory-v1` profile:1.5GiB startup memory,1GiB continuous memory reserve,280MiB disk startup,256MiB disk reserve, and24MiB output cap. It completed in23.924 seconds with8,392,704 allocated output bytes. Sampled aggregate child RSS peaked at336,650,240 bytes; waited-child peak individual RSS was323,272,704 bytes. Both output streams reached EOF, stderr was empty, and no resource violation occurred.

An earlier startup attempt did not launch Torch because its high-memory headroom check refused. That attempt, both unexecuted collector drafts, and all resource-only differences remain separate evidence. No qualification is transferred from the earlier profile. The original native900,000,000-byte startup and512MiB running disk reserve remain unchanged.

## Reproduction

Use the existing pinned virtual-environment entrypoint and preserve the actual wheel and pip-install receipt:

```bash
python -I -S -B tests/rankn_clone_leaf_overlap_v1/reference.py \
  --python "$TASK_ROOT/torch-reference/bin/python" \
  --wheel "$TASK_ROOT/reference-wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl" \
  --pip-install "$TASK_ROOT/torch-reference-install.json" \
  --output "$TASK_ROOT/clone-overlap300-reference-fresh"

python -I -S -B tests/rankn_clone_leaf_overlap_v1/read_reference.py \
  --reference "$TASK_ROOT/clone-overlap300-reference-fresh" \
  --output "$TASK_ROOT/clone-overlap300-reference-readback-fresh"
```

The reference-only reader needs no native execution lock. The native `binding.py` deliberately requires a real observed cold-build lock before accepting any2711 executable. The forthcoming native and raw-replay entrypoints preserve every complete original clone/gradient/Owner predicate through whole-driver inverses. They add independent60025 rejection controls for all overlapping inputs while keeping that retained-view domain unchanged. Until those actual native runs complete, this package grants reference qualification only.
