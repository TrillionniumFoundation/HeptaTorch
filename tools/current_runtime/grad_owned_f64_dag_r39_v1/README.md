# Owned-gradient getter on the F64/DAG partition

This capsule fixes ownership of an already published gradient handle. Each successful public getter now returns one owned reference, including repeated reads of the same gradient. The first publication retains the existing behavior. The change is restricted to `ranknmmad3128_previous_gradient_get_public`; the other 3,877 function bodies are unchanged.

## Reproduce the source

Use the exact F64/DAG source produced by `tools/current_runtime/f64_dag_partition_r39_v1/apply.py` as the parent. Both input hashes are checked before writing a fresh output directory.

```sh
python3 -I -S -B tools/current_runtime/grad_owned_f64_dag_r39_v1/apply.py \
  --base /absolute/path/to/f64-dag-source \
  --output /absolute/path/to/new-owned-gradient-source
```

The parent runtime SHA-256 is `0f6a459a27cf7e6be2ce518bc6d49444d792a2b54ed6b414e506628df5e6c581`; its manifest SHA-256 is `a2bb4bd269e3169a0a85f394683a6fc44ca4309eebffdef42664affd3158155f`.

The output contains the pinned builder, stack inspector, runtime source, manifest, and 34 compilation units. It has 3,878 functions, 39,759 blocks, and 177,997 instructions. The exact target runtime SHA-256 is `c150dda5dd26fab1cdccf85219633a565522e9bbb5b901201398327861fb069e`; the target manifest SHA-256 is `8301a48322f2012b4484369f8da0e576253b250d567d3d2793b72bf05ad4efd5`.

Only unit 14 changes. Applying the inverse restores every parent unit and the full runtime byte for byte. Source external calls increase from 32,626 to 32,631, leaving 137 entries below the unchanged 32,768 boundary. The complete source report records every input and output.

## Validation already performed

- **Two independent cold builds:** each compiled all 34 units and linked with the pinned native tools. All 34 object files, the link request, final image, compiler, and linker match byte for byte across the two builds. The pair reader also checked unchanged full bytes and nine physical file fields.
- **Native image:** 14,569,472 bytes; SHA-256 `eec6deae9f18d28a2c404006ac23caa289e7265bc37af4f5b29035b783fb2410`.
- **Ownership controls:** 31 sessions covering 13 native-only cases, 13 cases with the bounded frontend companion, and five repeated/backward getter cases. All matched their recorded expected semantics and wire frames. The checks confirmed that all 18 separately released handles were revoked.
- **Limits:** all 14 original compiler/linker limits are unchanged. The observed stack path is 392,000 bytes plus a 4,096-byte reserve.

The reports are in `evidence/source-replay-report.json`, `evidence/controls31/report.json`, and `evidence/two-cold/report.json`. They retain their original paths and identities. Referenced private evidence paths are provenance, not a claim that those paths exist in another checkout.

The ownership controls use a fixed 13-module client and its bounded companion. They do not qualify an arbitrary current Python frontend, and their finite checks do not transfer all earlier numerical results to this image. The default runtime remains unchanged. All 17 project-wide completion gates remain HOLD.

## Public source contract

`old-function.hepta` and `new-function.hepta` contain the entire before and after function. The applicator checks both hashes, the parent source, the builder and inspector, all unit limits, the exact whole-unit inverse, and stable input bytes and metadata before and after publication. Existing output directories are refused.
