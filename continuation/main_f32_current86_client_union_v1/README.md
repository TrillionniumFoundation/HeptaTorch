# Complete main/current86 public client source

This independent profile, `main-f32-current86-public-source-v1`, combines the two complete 14-file Python clients of the fixed main F32 export and current86. It uses the unchanged 4,393-function / 64-module / 24,362-call HIA source composition from `main_f32_current86_source_union_v1`. It does not include the later main capacity variants or the independent AdamW addition.

## Whole-file decisions

| File | Complete source retained | Resolution |
| --- | --- | --- |
| `__init__.py` | current86 | Retains the original main exports and the existing integer, comparison, Heaviside and pow exports. |
| `_functional.py` | main | Keeps the complete new main layers, inplace activations and normalization conversion paths. |
| `_functional_binary.py` | current86 | Retains every main function and adds the existing 17 integer/comparison helpers. |
| `_functional_ops.py` | current86 | Retains every main function and adds sign and bitwise_not. |
| `_rankn.py` | current86 | Keeps physical metadata plus the existing empty-offset and prefix-product checks. |
| `_tensor.py` | Complete main with 11 reversible literal changes | Adds current86's 48 methods and its six explicit common-method resolutions. |
| `nn.py` | main | Keeps the complete main layer, load-state and representation changes. |
| `optim.py` | main | Its first 20,596 bytes are exactly the complete current86 file; the main Adam implementation follows. |

The other six files are identical between both parents. The output has 14 complete files and 343,773 bytes. Five files differ from the main client; four differ from current86. No numerical kernel is implemented in Python by this composition.

## Explicit same-name behavior

The combined Tensor has 220 complete function definitions. It retains 212 current86 definitions and 166 main definitions byte-for-byte. Current86's only changed definitions are `_saved_failure_message` and `backward`: the former is the complete main extension, while the latter keeps the complete main body and adds only current86's existing `retain_graph=None` normalization and `inputs` dispatch. The original ordered `_backward_inputs` helper remains byte-identical.

The main Tensor definitions replaced by complete current86 definitions are `_binary`, `__neg__`, `abs`, `clone`, and `__bool__`. These retain the existing rank-N integer, Bool-clone and truth-value behavior. Main's Conv2d, softmax/log_softmax, inplace activation methods, normalization storage slot, gradient-node classes and complete Saved-error explanation remain. The integer APIs preserve their existing untracked I64 Tensor/Tensor scope; this package does not broaden them to arbitrary Scalar overloads or autograd.

For `_functional.py`, the three deliberate same-name main resolutions are `hardswish`, `mish` and `_normalization_f32`. For `nn.py`, they are the complete `Module._load_from_state_dict`, `Module.load_state_dict`, its nested `load`, and `Hardswish.extra_repr`. Thus the main representation policy is explicit, rather than a claim that every old representation is unchanged. All other common function bodies remain exact. Original Tensor identity hashing is retained.

## Production interface

The caller must already have the complete 96-file main recovery output and the complete 110-file HIA source-composition output. This producer first invokes the frozen parent `read_source`, including its original main recovery and original builder source gates. It then materializes the unchanged source82 plus the merged client14 in a fresh separate output.

```sh
python3.12 -I -S -B continuation/main_f32_current86_client_union_v1/apply_client.py \
  --mode run \
  --repository REPOSITORY \
  --input REPOSITORY/continuation/main_f32_current86_client_union_v1/input.json \
  --input-sha256 af1aea9d3068f8bc3637e550a1768b574c8c5266ecdd1a36cd609e048997c1cf \
  --recovery-output EXISTING_RECOVERY_OUTPUT \
  --source-output EXISTING_SOURCE_UNION_OUTPUT \
  --output FRESH_PUBLIC_SOURCE_OUTPUT
```

Use the same arguments with `--mode read` in a fresh interpreter for independent whole readback. `bind(repository, input_path, input_sha256)` returns `root, U, R, UI, upin, I, input_fact`. Both `run_client` and `read_client` take those seven values followed by `recovery_output, source_output, output`.

The output is exactly 82 files under `source82/`, 14 under `client14/`, and `REPORT.json`. The source82's historical client subset stays unchanged. The separate client14 is the intended public source set. On actual execution the producer compiles every Python file, uses AST source ranges to verify every function/class resolution, imports all 14 modules under a fresh private namespace, verifies the existing `nn.functional` alias and public entries, and removes that namespace afterward. It does not start a native process or perform Tensor numerical operations. The independent reader redoes the complete source/import checks and compares the full report as bytes and values.

## Qualification boundary

The hosted review passed 708 checks over 247 complete inputs (66,878,763 bytes), including a complete replay of the parent 4,393-function SOURCE review. Hosted JavaScript checks are not CPython execution. This package has not yet run its Python materializer, compiled or linked the new native image, or exercised these combined public APIs numerically. The original 14 HIA limits and all source/build boundaries remain unchanged. Existing results for different 4,230- or 4,393-function profiles are not transferred. No successful CPU oracle selection is manufactured.
