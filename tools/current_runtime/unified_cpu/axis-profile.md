# Common CPU image with integral axis product

This opt-in composition adds the opcode **130** route to the exact #121
790-function source. It keeps unary 3/22 dtype-dispatched (F32/F64 frac,
Bool/I64 whole product) and unary 3/25 as the existing last-axis integral
product without keepdim. Callers of #119's historical integral **3/26**
must instead send **(130, token, -1, 1)** on this image. The two
interfaces are semantically equivalent for the tested #119 scope, not
wire-compatible. Unary 3/26 stays unavailable to integral inputs on the
common image; #118's separate abs image is not included here.

The projection requires an explicit F64 `trunc` signaling-NaN policy.
`quiet` preserves the historical #121 implementation. `preserve`
restores the original rounding component's behavior for F64 trunc only,
without changing floor, ceil or frac, and is the profile whose full
common suite is qualified on the Dot AVX2-reference host. On that host the
same locked Torch wheel preserved the signaling encoding. The historical
common image and the new `quiet` axis image both stopped at the same
scalar case after 553 successful comparisons; the historical #121 pass
and its own opposite-profile failure remain untouched. No hardware,
libc or CPU dispatch mechanism is inferred from these observations, and
the projector neither guesses nor measures the policy during execution.

## Reproduction

Prepare the exact common source as in [README](README.md), set
`LEGACY` to the [exact #119 qualification JSON][legacy], and set
`P` to a new work directory. Run the following per independent build:

```sh
R=tools/current_runtime
U=$R/unified_cpu
D=$R/opt_in_integral_prod_axis
python3 -I -B "$U/project_axis_profile.py" \
    --common-source "$WORK/forward/source/runtime.hepta" \
    --f64-trunc-snan preserve --output "$P/source"
python3 -I -S -B "$R/build.py" --manifest "$P/source/manifest.json" \
    --source-root "$P/source" --compiler "$COMPILER" --linker "$LINKER" --output "$P/build"
"$HEPTA_TORCH_PYTHON" -I -B "$U/qualify.py" --repository "$PWD" \
    --build "$P/build" --output "$P/common"
"$HEPTA_TORCH_PYTHON" -I -B "$U/qualify_legacy_keepdim.py" --repository "$PWD" \
    --build "$P/build" --install-report "$INSTALL_REPORT" \
    --legacy-report "$LEGACY" --output "$P/legacy"
for check in qualify resources; do
    "$HEPTA_TORCH_PYTHON" -I -B "$D/$check.py" --repository "$PWD" \
        --candidate "$P/build/heptatorch" --install-report "$INSTALL_REPORT" --output "$P/$check"
done
```

As in the existing common qualifier, the locked install report must also
be available at the checkout's `build/pytorch-install.json`. The replay
checks live pinned Torch output and exact historical rows, input
preservation, separate native physical Storage/Version IDs, release
survival and refusal of the old integral opcode with owner unchanged.
See [the receipt](../../../validation/unified-axis-keepdim/evidence.json)
for scope and exact digests. This does not replace the default image or
qualify abs, Conv2d, spatial AD, accelerators, or full PyTorch.

[legacy]: https://github.com/TrillionniumFoundation/HeptaTorch/blob/0fe6bf337b4dd70e0e2e7d0b2a5730d7eaa60171/tools/current_runtime/opt_in_integral_prod_keepdim/qualification.json
