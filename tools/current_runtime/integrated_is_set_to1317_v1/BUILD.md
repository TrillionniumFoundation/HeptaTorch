# Build the complete 1,317-function candidate

Use CPython3.12 with assertions enabled and provide these exact HIA native tools:

| Tool | SHA256 |
| --- | --- |
| stack-module-compiler | b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f |
| stack-linker-session | 761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e |

The repository stack inspector at tools/stack_budget/inspect_stack.py must have SHA25671b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92. Tool binaries are supplied separately. Output directories must not already exist.

```sh
HEPTA_CORE=tools/current_runtime/integrated_is_set_to1317_v1
python3.12 -I -S -B "$HEPTA_CORE/partition_portable.py" \
  --runtime "$HEPTA_CORE/aggregate.hepta" \
  --rng "$HEPTA_CORE/rng03.hepta" --owners "$HEPTA_CORE/owners.hepta" \
  --name is-set-to1317-own-cold --prefix issetto1317 \
  --expected-build evidence/is-set-to1317-source-cold-portable-20261212/actual/cold/build.json \
  --output /tmp/heptatorch-issetto1317-source

python3.12 -I -S -B "$HEPTA_CORE/build_portable.py" \
  --manifest /tmp/heptatorch-issetto1317-source/manifest.json \
  --source-root /tmp/heptatorch-issetto1317-source \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /tmp/heptatorch-issetto1317-native
```

The partition step binds all26 source/object identities and the known image from the included actual build report. The build then invokes the native HIA compiler and linker, checks the complete stack budget, and refuses any mismatching object or executable. Expected image SHA256: `f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71` (5,668,864 bytes).

This exact source was also built in an isolated relocated repository with the same two CLI entry points. All26 complete object bytes and the entire executable matched. The verification retained the original compiler/linker resource limits and the120-second limit per native tool. Runtime numerical and lifetime results are recorded by their separate qualification gates.
