# Complete native-envelope paired cold build

This entry reexecutes all fifteen unified source stages, uses the unchanged strict native parser before partitioning, and builds the exact resulting source twice in fresh directories. The admitted source is 8239041 bytes, SHA256 46ec791293fafe7e96aa8bc8894a1caec8e9d8ab70334d18c86633cee8bdc8c0. All 2,611 complete function bodies and their order remain byte-identical to the previous shared unified source; the complete source inverse restores every removed top-level LF byte.

The previous candidate01 stopped at source partitioning before invoking any native compiler. That failure and its original reports remain separate records. This new package does not change the old partition parser or frozen sources.

The build.py entry derives the full original paired builder through counted edits and verifies its entire reverse transformation. All nine original process/file helpers and the complete two-build native sequence are byte-identical. Unit counts and product counts come from the actual partition. Each emitted source unit, object, toolchain file, link request, empty stderr file and ELF must be equal across both independent builds.

## Checkout usage

The following paths are relative to a checkout containing all committed source producers; absolute input artifact paths are also accepted. Supply or restore each exact predecessor artifact and the fixed compiler/linker explicitly. No production entry relies on a particular remote host path, and no default compiler bootstrap is claimed.

    python3 -I -S -B tools/current_runtime/unified_native_envelope_build_v1/build.py \
      --parent runtime-inputs/shared-unified2611.hepta \
      --configuration tools/current_runtime/unified_native_envelope_build_v1/configuration.example.json \
      --compositor tools/current_runtime/unified_native_envelope_v1/compose.py \
      --compiler toolchain/stack-module-compiler \
      --linker-image16 toolchain/generator-session-linker-image16 \
      --output build/unified-native-envelope-cold

The configuration binds the complete nested predecessor configuration and exact parser. All complete inputs, source inverse proofs, process logs and native products are reread after both builds. This is a build-only qualification. Same-image numerical, Owner, lifecycle, resource and original regression gates remain required. Original strict MKL failures stay failures.
