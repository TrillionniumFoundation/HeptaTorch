# Ordinary F32 Adam: source, stored records and cold build

This gate locks the complete source snapshot published at commit `cfffcd303d722d6db678ab1e27c765126a12fd26`. It binds all 72 files in `tools/current_runtime/ordinary_f32_optim_adam_r46_v1` (31,786,781 bytes), 46 source shards, 3,995 restored members, 2,283 unique content blobs, both complete parent source/client trees and the pinned compiler and linker.

The runtime contains 4,359 HIA functions in 64 modules, with 23,950 external call relocations. The exact reconstructed native image is 16,773,120 bytes with SHA-256 `6b28f8d90e01c26dd2b98dcbc1a4f100e7303429b5e298b490710d7c84014e2c`. Its original 16 MiB image limit and all 14 original resource limits remain fixed.

## What this gate verifies

The runner restores every source and evidence member, verifies its complete bytes and mode, and reconstructs both original 82-source/14-client parent trees. It preserves the original HIA owners and ABIs, and rederives the package's 8,192 normalized seed bins and 156 original square-root observations through the existing pure arithmetic verifier.

The original Adam comparer is executed against its frozen 96 reference and actual records. The gate checks all 3,175 evidence members, 96 Owner records, 96 complete wire replays and 124,368 request frames. It retains the original progression of 0, 20, 69, 74 and 96 passing cases, including the original failures. The three parameter-identity projections remain bounded by the package's recorded inverse maps.

A recursive scan covers restored payloads and the public namespace, including JSON strings, Python literals and declared hex/base64 text. The runner then performs 64 fresh compilations and one fresh link, verifies all 65 outputs byte for byte and independently reconstructs the entire linker input and its 23,950 relocations.

This is stored-record comparison and source-only compilation. It does not execute fresh HeptaTorch or Torch behavior, promote the default runtime, inherit the fa36 behavior population, qualify the entire optimizer subsystem or complete the PyTorch rewrite. The Adam behavior scope remains the package's frozen ordinary CPU F32 96 cases.

## Run

Use Linux x86-64, the Python standard library and enabled Python assertions:

```sh
python3 -I -S -B tools/ci/ordinary_f32_optim_adam_rebuild_r46_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/fresh-validation \
  --lock-sha256 42890b2592b780b9673a5b3db1390274760a736cdf9ee4f01458f0f18ca5cc6d
```

The workflow has read-only repository permissions and pinned action revisions. It retains the restored files, complete process logs, comparison results, cold objects and native image in the run artifact. `VALIDATION.json` records the completed local execution on this exact gate and source lock.
