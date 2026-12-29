# Module gradient lifecycle: isolated client control repair

This package implements and qualifies one complete `nn.Module.zero_grad` method replacement in the two R53 clients and the canonical client embedded in `source82`. It preserves ordinary Python truth conversion for `set_to_none`, evaluates that conversion only when a parameter has a gradient, and emits the exact upstream replica warning before modifying any parameter. Tensor arithmetic, gradient binding, clearing, versions, and storage release continue to use the unchanged HIA native image. No `Parameter` or optimizer method changes are included in this client increment.

The input is the complete 110-file R53 source index `6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5`. The client-only successor index is `04c730b5194ab5a11d59f9a1b1fa34387e131ff19d6d673501ec850eca263bef`. Both runs use the same 16,764,928-byte native image `b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6` and its complete original 64-compiler/one-linker build report. All fourteen original limits are unchanged. This client increment performs no cold build.

## Observed complete native comparison

The fixed plan contains 187 cases per client, including shared gradients, tied parameters reached through several modules, caller-held and explicitly released gradient wrappers, three repeated clears, disabled `requires_grad`, absent gradients, tracked leaf/nonleaf gradients, native SGD/Adam/backward sequences, lazy truth conversion, and replica warning filters.

| Recorded execution | Main client | Canonical client | Native transports | Complete frame pairs |
| --- | ---: | ---: | ---: | ---: |
| Original v1 baseline, preserved | 84/187 | 84/187 | 374 | 20,581 |
| Corrected v2 baseline | 88/187 | 88/187 | 374 | 20,617 |
| Client repair, unchanged v2 tests | 105/187 | 105/187 | 374 | 21,014 |

Every one of the 1,122 native processes terminated with exit zero, complete EOF and empty stderr. Failing assertions remain failures in the qualification reports; the enclosing controllers exited nonzero. The v2 comparison has 17 newly passing cases per client, no regressions, and 82 unresolved HIA failures per client. The 17 gains are the 14 fixed truth-conversion cases and three replica-warning cases. The 82 remaining failures comprise 42 opcode-8 lifecycle failures, 36 high-rank Half/BF16 Parameter construction failures, and four high-rank tracked-gradient binding failures.

The original v1 test incorrectly required a retired public handle to reappear after the caller explicitly released its gradient wrapper. The separately frozen v2 corrects that condition only for the released-wrapper cases. It still requires the same storage identity, version identity, values and version increments, and it retains exact wrapper/handle identity when the caller holds the wrapper. The original v1 tests and every original failure are preserved. See `tests/integrated_module_gradient_r54_v2/CORRECTION.json` and its exact inverse receipt. The 187-case plan is byte-identical between v1 and v2.

## Upstream reference

`upstream/pytorch/torch/nn/modules/module.py` is the complete unchanged file from PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`, Git blob `5e655d116e2472b7520cab9302e9503a53d3d512`, SHA256 `6e1d498b3b1997725aae48fcda347149d2fa093f4f5854490268bb4af75b1b81`. The original license and file custody are included.

`contract.py` executes the complete original method AST with nonnumeric control probes: 29/29 passed. `oracle.py` executes the entire unchanged upstream module file with the locally available PyTorch 2.10.0+cpu Tensor/optimizer backend, git `449b1768410104d3ed79d3bcfe4ba1d65c7f22c0`: all 187 planned scenarios passed. That reference is explicitly a frozen Module implementation with a 2.10 Tensor backend; the frozen 2.15 wheel was not executed. The exact reference record is in `evidence/UPSTREAM_REFERENCE.json`.

## Reproduction

Use Python 3.12+ with isolation, disabled site loading, and disabled bytecode output:

```sh
python3 -I -S -B tools/current_runtime/integrated_module_gradient_r54_v1/client_apply.py \
  --parent /absolute/path/to/restored-r53/candidate \
  --parent-index /absolute/path/to/restored-r53/COMPOSITION_INDEX.json \
  --output /absolute/path/to/fresh-module-client

python3 -I -S -B tests/integrated_module_gradient_r54_v2/qualify.py \
  --candidate /absolute/path/to/fresh-module-client/candidate \
  --composition-index /absolute/path/to/fresh-module-client/SOURCE_INDEX.json \
  --source-index-sha256 04c730b5194ab5a11d59f9a1b1fa34387e131ff19d6d673501ec850eca263bef \
  --binary /absolute/path/to/native/heptatorch \
  --expected-sha256 b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6 \
  --build-report /absolute/path/to/native/build.json \
  --output /absolute/path/to/fresh-module-captures --label module-client-repair
```

The expected result on this client-only successor remains `FAIL`, with 210/374 cases passing. This is an implemented, measured partial repair; it does not qualify the complete Module contract or a complete PyTorch rewrite.

`evidence/client-v1/COMPLETE_CAPTURES.tar.xz` contains all 7,907 archived files, including all original request/response bytes, transport and case records, controller stdout/stderr, complete reports, the client successor index, and all three complete changed client files. `CAPTURE_INDEX.json.gz` binds every member. `READBACK.json` independently decodes and hashes every member and records the exact before/after gains and failures. The archive contains 45,309,639 uncompressed bytes. Its SHA256 is `2bc69ab273776f21e28d29065413a47240ba50bdb614cb682e4905eba2633963`.
