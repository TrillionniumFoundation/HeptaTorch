# Current96 Python iteration protocol

This small successor adds `Tensor.__iter__` to both complete Python clients in the fixed current96 Mish/P1 assembly. Iteration calls the existing native `unbind(0)` path and returns its Python tuple iterator. A scalar raises `TypeError("iteration over a 0-d tensor")` immediately. Native selection continues to own tensor values, storage aliases, shared versions, graph edges, and lifetime.

The overlay changes two client methods and no HIA source. `apply.py` verifies every byte of all 82 source files and both 14-file clients against the fixed Mish package, rejects missing or extra files, checks the exact inverse of each client change, and reads back the complete output. It neither edits the frozen parent nor copies a recorded native image into the output.

## Apply

From the repository root, after assembling the current96 Mish baseline:

```sh
python -I -S -B tools/current_runtime/current96_iteration_r47_v1/apply.py \
  --base-assembly build/current96-mish \
  --output build/current96-iteration-r47
```

The output contains `source82`, `client14`, `canonical-client14`, complete file identities in `ASSEMBLED_FILES.json`, and the finite assembly claim in `REPORT.json`.

## Native execution evidence

`EVIDENCE.json` records executions against the newly compiled Mish image with SHA-256 `9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43`. That build compiled all 64 units from the complete 4,415-function source and reused no object files. The iteration change does not require a different native image.

The fixed matrix includes 12 dtypes, ranks one through six, scalar rejection, zero-length first axes, zero-length trailing axes, noncontiguous views, shared Storage/Version identity, source mutation through a row, iterator exhaustion, released-parent lifetime, and elementary F32/F64 derivatives with repeated backward.

| Client | Cases | Passed | Failed |
| --- | ---: | ---: | ---: |
| Original matching Mish/P1 | 144 | 0 | 144 |
| Matching client with iteration | 144 | 132 | 12 |
| Canonical client with iteration | 144 | 132 | 12 |

The 132 newly passing cases are compared by case identifier with the original matching client. The runner executes the real native image and preserves every request/response trace. Expected values and derivatives use fixed elementary constructions; PyTorch was not executed, and this is not a full PyTorch qualification.

## Reproduce the complete matrix

```sh
python -I -S -B tests/current96_iteration_r47_v1/qualify.py \
  --client build/current96-iteration-r47/client14 \
  --native build/development/cold/heptatorch \
  --native-sha256 9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43 \
  --output build/current96-iteration-qualification
```

Use `canonical-client14` to run the second client. The output directory must be new. `RESULT.json` contains all observations; `traces/` contains the complete wire traffic. The runner exits nonzero whenever any requested case fails, including the known native blockers below. It does not suppress those failures or mark them as passes.

## Remaining native blockers

- Eight non-gradient cases: rank-five and rank-six `int8`, `int16`, `int32`, and `uint8` tensors reach native status 7. These require a generic rank-N constructor/alias extension independent of the Python iteration protocol.
- Four tracked cases: rank-five F32/F64 iteration into rank-four views is rejected by native status 7 for one-output and both-output backward graphs. The current retained rank-N view constructor requires output rank at least five. This overlay does not change that native restriction.
- Numerical gradients pass for rank-two and rank-four F32/F64 inputs. For the recorded two-output sums, the first/second accumulated gradient version is 1/2; for the one-output sums it is 0/1. The runner records these versions without asserting a fresh PyTorch equivalence claim. Shared `UnbindBackward` grouping and exact provenance remain separate work.

Native rank-transition experiments live only under ignored `build/` directories. No unqualified experimental HIA changes are included in this package. Full-rewrite acceptance remains open.
