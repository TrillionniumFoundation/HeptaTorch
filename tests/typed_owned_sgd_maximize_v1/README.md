# Typed owned SGD maximize: independent actual96 gate

This package preserves its own 96 fixed recipes and separately executed
official-Torch reference. The original momentum168 population and observations
are unchanged. The actual reference uses
`torch.optim.SGD(..., maximize=True, foreach=False, fused=False,
differentiable=False)` with finite nonnegative F32 learning rate and momentum,
zero dampening/weight decay and false Nesterov.

The full96 gate passed on the same combined2269 native image as momentum168:
SHA-256 `57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126`.
It executed 480 defined-gradient updates, 288 None skips, 96 actual zero-valued
gradient operations, 1,824 exact complete-Owner refusals and 9,912 frames.
Every raw16 numerical bit, metadata field, real view/base relationship,
Version and ownership census matched the separately observed reference.

## Fixed actual coverage

The population SHA-256 is
`5ec668c331493c12c2ec1d479914b50b98717e4c904b8fa818b841f080f6d2ab`.
It covers Half/BFloat16, ranks5/64, counts0/1/31/32/33/65, and momentum
0/0.1f/0.9f. There are 36 finite recipes, 36 nonfinite-gradient recipes,
four nonfinite-parameter recipes and 20 scalar-special recipes. Twelve recipes
use defined empty gradients; these remain distinct from None.

Every defined step records a separately executed actual Torch `neg()` result.
The first momentum buffer is compared to the raw negated gradient. Later
momentum steps are checked against actual `mul_` followed by actual `add_`;
the intermediate images and two Version increments are retained. The reference
executes the real optimizer step as well. It uses no arithmetic model and never
substitutes a negative learning rate for maximize. NaN signs/payloads, infinities,
signed zeros and scalar tails are retained as raw16 bytes. The observations
include 102 multiplication stages that distinguish the original F32 momentum
coefficient from an incorrectly typed-rounded coefficient.

The official CPU Torch2.15.0 wheel and all 12,567 immutable installed members
are verified before and after execution, with AVX2 fixed. The exact whole wheel
SHA is `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.

## Execute and read every Owner back

```sh
"$TORCH_PYTHON" -I -B tests/typed_owned_sgd_maximize_v1/reference.py \
  --wheel "$OFFICIAL_TORCH_WHEEL" --output "$FRESH_REFERENCE"
python3 -I -S -B tests/typed_owned_sgd_maximize_v1/run.py \
  --binary "$FRESH_NATIVE" --reference "$FRESH_REFERENCE" --output "$FRESH_RECORDS"
python3 -I -S -B tests/typed_owned_sgd_maximize_v1/owner_replay.py \
  --records "$FRESH_RECORDS" --output "$FRESH_OWNER_READBACK"
```

All 14,016 Owners were read back in full: 1,444 unique Owner manifests,
1,300 CAS blocks and 9,797,520,384 cumulative raw bytes. The replay checks the
exact snapshot, manifest and block census. `--case ID` is an explicit subset;
`--keep-going` can collect further mismatches but never changes them to PASS.

The real momentum view is expressed by opcode159's identity permutation and
must match the exact frozen identity-as_strided geometry and metadata.
Storage-only opcode147 aliases are not used to stand in for true views.
The runner uses pinned independent wire/physical readers and compares with
actual observations; no native implementation is imported as an oracle.

Complete raw reference and native streams were archived immediately after
their processes finished. The execution and readback receipts are under
`records/`. This bounded kind3 gate does not qualify arbitrary optimizer
options, arbitrary layouts, foreach/fused paths or a full PyTorch rewrite.
