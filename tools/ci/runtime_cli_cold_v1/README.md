# Three native builds through the public runtime CLI

This job closes the gap between a working original builder and the user-facing build launcher. It executes the eight original cold prerequisites through common2678, then builds common2699, common2711 and common2712 through `tools/runtime_cli/build.py` in order. Each launcher call must complete and accept the original build receipt; the coordinator rereads every produced unit source and object and checks the registered aggregate and native image hashes.

```bash
python3.12 -I -S -B tools/ci/runtime_cli_cold_v1/run.py \
  --execute --output /absolute/path/beside/HeptaTorch/fresh-cli-cold
```

Use a fresh output directory outside the source checkout. The original fixed input capsules, original producer files and image16 compiler/linker are required. The workflow supplies the exact sparse checkout closure. It preserves complete process output, source copies, build products, resource observations and failures in its artifact.

The result establishes three complete native builds via the public CLI. It does not run numerical PyTorch compatibility cases or change the canonical default runtime. The earlier local common2712 launcher attempt lost its terminal connection; it remains unconfirmed and is not replaced by a fabricated local result.
