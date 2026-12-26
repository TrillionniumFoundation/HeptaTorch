# Tensor integral scalar conversion — finite actual contracts

This package adds only `Tensor.__int__` to the explicit canonical Python client at `adeaab4c17ebe6afe4b66e47a68a8990650ff8aa`. Its original 14-member client overlay is retained in full, as is the inverse. Existing methods, HIA source, and the native image are unchanged. Apply only the new method to a later canonical client; do not replace that later file with this historical whole-file context.

The complete new method is 727 bytes, with one additional separator newline. A non-singleton Tensor raises the original `ValueError` text. Floating tensors use Python's unbounded integer conversion, including the original NaN/infinity failures. Complex tensors preserve the checked int64 domain, including nonzero imaginary components and the exact upper bound. The conversion does not emit the warning belonging to `__float__`.

## Recorded actual execution

The fixed Python 3.12.16 / Torch 2.15.0+cpu environment satisfied all eleven original provenance predicates. A finite matrix contains 96 literal inputs across int64, bool, float32, float64, complex64, and complex128, with three call forms per input. Inputs stay within rank 0–4; no high-rank or geometry path is added.

- Reference: all 288 observations completed.
- Original canonical client: all 288 conversion comparisons failed because the integral slot was absent. The full failure report is retained.
- Candidate: all 288 observations matched the actual reference under unchanged original `common_utils.TestCase` assertions.
- The same already-cold native image was used for both native executions. Baseline/candidate have 194/1,238 complete paired frames. Each has 14 complete ownership observations and exact full raw replay, with clean native and replay exits.
- At each of the six dtype boundaries, all 96 input descriptors and all eight ownership tables remained unchanged.

These are explicit contract-derived tests. The complete upstream mixed int/float/complex scalar-cast tests, slicing test, and Dynamo methods are preserved for scope, but were **not** claimed or run as whole tests. No full SOURCE, compiler, cold build, graph-lifetime qualification, or seventeen-gate completion is inferred.

## Offline replay

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_integral_scalar_static_r46_v1/replay_local_static.py --output /tmp/integral-static-result
```

Use a new output directory outside the package. The command checks every physical member and Git blob identity, reconstructs every logical record, verifies the entire fourteen-client inverse, repeats the independent negative checks, validates all fixed contracts, and inspects every recorded frame and complete Owner snapshot. It does not import Torch or execute the native program.

Raw runtime JSON integers, binary frames, and ownership bytes are not rewritten. Public host/job identifiers use explicit reversible equal-length aliases; the original byte pins and projection map are kept separate. Private original records and identity maps are not package members.

The first offline packaging CLI failed at a Python-version AST rendering comparison. Its complete terminal and exact code/request inverses are retained. The final runner separately reproduces compact preparation hashes and Python 3.12 actual-worker hashes from the same unchanged complete source methods; it does not omit or relax either check. Product/reference/native executions were not repeated.
