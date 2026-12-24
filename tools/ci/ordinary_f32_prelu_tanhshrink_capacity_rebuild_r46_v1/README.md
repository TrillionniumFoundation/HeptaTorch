# PReLU, Tanhshrink and capacity portable source gate

This gate verifies the complete source snapshot published at commit `c2ed08bd0677c1ceb044f3640fbdd9a7b439f0b5`. The lock binds all 70 namespace files (30,324,789 bytes), 43 source shards, 1,722 restored members, 974 unique content blobs, four complete parent source/client trees, the compiler and linker, and every one of the 65 original cold products.

## Results being verified

The runtime contains 4,352 HIA functions in 64 modules. It has 24,060 external call relocations. The reconstructed image is 16,764,928 bytes with SHA-256 `4b2f88beb8316e5773921e5464b701aa6d69cce2b0c963abbdd2e0e6ea34eb8b`.

The stored behavior population contains 3,522 observations: 3,443 passed and 79 remain open. All original 3,354 cases passed. The additional Frac population has 89 passing cases out of 168; its 79 gradient-version differences remain explicit failures. The gate reruns all 17 frozen comparers, verifies these exact declared results, and preserves the Frac comparer's expected exit code 1. A passing gate establishes faithful source reconstruction, comparison replay and exact cold compilation.

Fresh native behavior and Torch executions are not part of this source gate. The default runtime remains unchanged, and full PyTorch rewrite acceptance remains open.

## Run

Use Linux x86-64 and the Python standard library, with Python assertions enabled:

```sh
python3 -I -S -B tools/ci/ordinary_f32_prelu_tanhshrink_capacity_rebuild_r46_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/fresh-validation \
  --lock-sha256 406caa8d3967683feb1a53c992ed27bcb1495e06ce9460bd54ab7d5b0558f92e
```

The runner checks every restored file and mode, reconstructs all four complete 82-source/14-client parent trees, recomputes the unchanged stored qualifications, performs 64 fresh compilations and one fresh link, independently reconstructs the entire link request, and compares all 65 products byte for byte. Original resource limits remain fixed.

The workflow retains reconstruction files, all compiler and linker products, complete standard output/error and process results as a run artifact. The workflow uses read-only repository permissions and pinned action revisions.
