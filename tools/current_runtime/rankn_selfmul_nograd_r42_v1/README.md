# Native high-rank F64 self-multiply under no_grad

`r41_selfmul_forward` now executes its existing native allocation and F64 multiplication when gradient recording is disabled, returning the newly allocated untracked tensor without recording saved edges. Enabled gradient mode follows the existing graph-recording path.

The change is one complete HIA function in `scan3920v1_08`, based on the cumulative R42 retained-query source. The 46-file inverse, public signatures, module dependency graph, other 3,964 function bodies and original toolchain limits remain unchanged. It removes two instructions and one external call; the cumulative image has 32,087 external calls, with 681 slots remaining under the 32,768 limit.

| Product | SHA256 |
| --- | --- |
| Parent native image | `44f85bdfef50ba0cb8015b286caeb0e7038b2c7f6c01bbae3fbc5caf3ffb2e40` |
| Candidate native image | `159438bc0b4de4386303500fcfc37557ad74dadba29c6172edb4ce37b9365068` |
| Complete candidate runtime | `b3e409cb0691f421e731c0313581e3d2a3fab5aa30f3fdaa793ffb4f0a161597` |

## Reproduction

First run the [retained-gradient state entry](../rankn_selfmul_grad_none_r42_v1/README.md). Set `R42_STATE` to its absolute output directory. With the default fresh-baseline invocation, set `V24_BASELINE` to `$R42_STATE/baseline-v24`; with `--baseline`, use that supplied directory instead. Use absent output directories:

```sh
python3 -I -S -B tools/current_runtime/rankn_selfmul_nograd_r42_v1/apply.py \
  --basis "$R42_STATE/source" --output "$PWD/build/r42-nograd-source"

python3 -I -S -B build/r42-nograd-source/tools/current_runtime/build.py \
  --manifest "$PWD/build/r42-nograd-source/tools/current_runtime/source/manifest.json" \
  --source-root "$PWD/build/r42-nograd-source/tools/current_runtime/source" \
  --compiler "$V24_BASELINE/toolchain/stack-module-compiler" \
  --linker "$V24_BASELINE/toolchain/stack-linker-session" \
  --output "$PWD/build/r42-nograd-native"

python3 -I -S -B tools/current_runtime/rankn_selfmul_nograd_r42_v1/run.py \
  --client "$V24_BASELINE/client" \
  --binary "$PWD/build/r42-nograd-native/heptatorch" \
  --expected-image-sha256 159438bc0b4de4386303500fcfc37557ad74dadba29c6172edb4ce37b9365068 \
  --output "$PWD/build/r42-nograd-cases"

python3 -I -S -B tools/current_runtime/rankn_selfmul_grad_none_r42_v1/replay_baseline.py \
  --baseline "$V24_BASELINE" \
  --binary "$PWD/build/r42-nograd-native/heptatorch" \
  --expected-image-sha256 159438bc0b4de4386303500fcfc37557ad74dadba29c6172edb4ce37b9365068 \
  --output "$PWD/build/r42-nograd-original-replay"
```

The last command intentionally returns exit code 2: four original sessions
asserted that no-grad self-multiplication was unsupported. Their first changed
responses now return an ordinary tensor. Subsequent replay requests contain the
old fixed handles, so those four raw replay tails cannot serve as semantic
comparisons. The complete raw replay remains `FAILURES_PRESERVED`; all other
2,453 sessions remain byte-for-byte equal.

Qualify this explicit domain extension with the full original and extended
controllers:

```sh
python3 -I -S -B tools/current_runtime/rankn_selfmul_nograd_r42_v1/qualify_domain.py \
  --repository "$PWD" --client "$V24_BASELINE/client" \
  --binary "$PWD/build/r42-nograd-native/heptatorch" \
  --wire-replay "$PWD/build/r42-nograd-original-replay" \
  --positive-cases "$PWD/build/r42-nograd-cases" \
  --output "$PWD/build/r42-nograd-domain"
```

The qualifier requires every original session and the four exact first
divergences. It runs both original sixteen-case controllers unchanged,
preserving fourteen passes and two admission-expectation failures in each.
Separate generated controllers replace only the single no-grad refusal block
with positive value, geometry, graph and ownership checks. A whole-file byte
inverse verifies that every remaining controller byte and the complete rational
oracle are unchanged. Both complete extended populations must pass all sixteen
cases, including subsequent backward, mutation errors, explicit cleanup and
saved-wire replay. The successful result is
`PASS_DOMAIN_EXTENSION_WITH_PRESERVED_LEGACY_REFUSALS`.

Run the same `run.py` with the parent image and its SHA256 into a separate output directory to reproduce the twenty original status-7 failures. The parent run returns exit code 2 and preserves every case, audit, cleanup result and saved-wire replay.

The native build compiles all 42 units and links once with the unchanged original compiler and linker. `PASS_NATIVE_BUILD_ONLY` is distinct from execution qualification. The candidate must also retain all sixteen gradient-state cases and all sixteen frozen actual-Torch backward-error cases; their commands are the corresponding parent runners with this candidate image and explicit SHA256.

## Fixed numerical and ownership population

The final twenty cases combine rank 5/64, leaf/dense-view/transpose/broadcast/offset inputs, and independent-ownership/nested-mode scenarios. Exact dyadic rational squares check every logical F64 output value. Native observations also check factory `requires_grad=True`, untracked output leaf status, absence of gradients, independent Storage and Version, preservation of input bytes and metadata, survival after input mutation/release, and restoration of gradient recording. Nested-mode cases use the explicitly tracked factory tensor to verify its exception and subsequent backward independently of the untracked outer operation.

All numerical work, allocation, writes, saved-edge decisions and cleanup execute in the HIA image. Python supplies scalar test data, controls thread-local grad mode, observes the protocol and computes the independent test oracle. Each original session has an additional complete saved-wire replay.

The exploratory run also identified a separate refusal when an enabled-mode self-multiply uses a leaf that already has a live tracked view. Its original runner and failed observations are retained in the qualification evidence. This domain remains a follow-up; the final fixed population measures mode restoration with the explicit factory tensor. Transposed-output forward stride compatibility also remains a follow-up. This increment qualifies logical values and native graph/ownership behavior, without asserting cross-engine forward-layout equivalence.

The [qualification record](QUALIFICATION.json) binds the cold native build,
twenty-case differential, complete old-wire result, full domain transition,
sixteen retained-gradient cases, sixteen frozen backward-error cases and live
client gate. Its evidence archive includes all new and domain-transition case
traces, including the original failures and exploratory observations. Complete
old replay bodies remain in the recorded execution output and are reproducible
with the command above.

The full-project acceptance remains `HOLD` across the seventeen subsystem contracts. The default runtime is unchanged.
