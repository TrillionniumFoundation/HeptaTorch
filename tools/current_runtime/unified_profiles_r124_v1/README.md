# Complete HIA runtime assembly with explicit math profiles

This producer reconstructs the canonical 3,128-function runtime and combines the high-rank leaf-matmul autograd implementation, elementary-function matmul inputs, computed-clone backward routing, and F64 no-grad fill. Each component is reconstructed from its complete pinned predecessor. Whole-function inverses and the full input inventory bind the resulting source.

The `baseline` profile preserves the existing elementary-function implementation. The `avx2_ha` profile selects the compensated AVX2-reference tanh implementation explicitly. The default is `baseline`.

| Profile | HIA functions | Source SHA256 | Native ELF SHA256 |
| --- | ---: | --- | --- |
| baseline | 3211 | 52007bfd0ee887a35a318e7d7fc94d39e0ce7d6249466c78e9ef27415344ab0f | eb6ea13ec0bc5e21e239b5b6c72cd535903abb1fe18f0c228d59f73efb9849ed |
| avx2_ha | 3216 | 8cbdcc8d759421c2fbcda323c527674aa37f6b98c68bf7b329975b1d65394fb2 | 75e347ba8a4a33267d4fea7cf57dd3531e1365922080e01133232a9933be75af |

Build from a complete checkout with the pinned native compiler and linker:

```sh
python3 -I -S -B tools/current_runtime/unified_profiles_r124_v1/build.py \
  --math-profile baseline \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/stack-linker-session \
  --output /new/output/directory
```

Use `--math-profile avx2_ha` to select the second profile. The optional `--parent` accepts only the exact complete canonical 3,128-function source. Omitting it reconstructs that parent from the checked-in source chain.

The source gate validates all 614 locked input files, complete component inverses, every function's SSA and calls, readonly admission closures, and the exact resulting source bytes. The build gate performs two independent cold builds with the original compiler and linker, preserving the 16 MiB image bound. Every emitted source, object, tool, link request, ELF, and file mode must match across the two builds.

Both profiles passed fresh cold builds after the execution-host reset. The complete original records were captured, independently restored, and saved in Library: 1,286 files / 491,336,459 bytes for baseline and 1,301 files / 503,860,170 bytes for avx2_ha. The earlier successful runs whose temporary files were lost remain historical observations.

These profiles are the integration basis for the subsequent high-rank graph-fill and partial-backward increments. Their component tests remain tied to the exact component source, native image, and reference profile; this package's cold-build result does not transfer their numerical qualification to the combined image. Full PyTorch replacement remains an open repository goal.

## Materializing a fresh Git checkout

Create the source checkout with `umask 022` so ordinary checked-in source files have mode `0644`. The existing source indexes also require regular single-link files and their declared physical modes. A checkout created under `umask 077` can contain byte-identical `0600` files and correctly fail those original checks.

The complete desktop reconstruction recorded in `reports/unified_profiles_r126_source_recovery_v1` first verifies every checked-in file against its Git blob and all 614 locked content hashes, then restores only the declared Git file modes in its isolated source checkout. It keeps the original failure and leaves all source bytes, source indexes and validation predicates unchanged. Both complete source profiles then reproduce the exact hashes in the table above under the original source gates. This is source reconstruction evidence; each new native image still requires its own actual numerical execution.
