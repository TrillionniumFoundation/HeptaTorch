# Adam F32 capacity increment

This increment replaces three complete HIA functions and adds one shared element function on top of the published [Adam implementation](../ordinary_f32_optim_adam_r46_v1/README.md), introduced by [cfffcd30](https://github.com/TrillionniumFoundation/HeptaTorch/commit/cfffcd303d722d6db678ab1e27c765126a12fd26).

Normal Adam and AMSGrad retain their typed entry ABIs. Shared arithmetic preserves the original floating-point operations, state access order, aliasing and early traps. The reciprocal-square-root correction function replaces seven repeated constant integer popcounts with exact packed prefix counts. Its partial-mask popcount is unchanged. The source equivalence proof covers all 8,192 group/offset pairs and the complete unsigned 64-bit input partition.

## Measured results

| Item | Result |
| --- | --- |
| HIA functions / units | 4,360 / 64 |
| Complete source / client files | 82 / 14 |
| External calls | 23,923, previously 23,950 |
| Target module machine-code text | 268,646 bytes, previously 271,116 |
| Other object files | All 63 byte-identical |
| Executable | 16,773,120 bytes |
| Executable SHA-256 | 1609e4b06727b5900000dd190eb5b3a33bb16062644eabd603772ae8594d1fb8 |
| Image headroom under the original limit | 4,096 bytes |
| Original Adam observations on this image | 96/96 |
| Owner checks / byte-exact replay | 96/96 / 96/96 |

The 2,470-byte reduction in the target module did not cross an image alignment page: the standalone executable has the same total byte count as its parent. These are real fresh compiler/linker measurements. Capacity in a different combined image must be measured by that image's own build.

OBSERVED96.json preserves all per-case comparison rows, unchanged control/reference identities, and original capture/comparison pins. Only private filesystem locations are omitted. The 96 cases are the frozen bounded Adam population with unchanged exact comparison rules. The full wire evidence is retained with the local execution record; this small increment does not duplicate that evidence archive.

## Rebuild complete source and all 65 products

From a complete repository checkout on Linux x86-64 with Python 3, use a fresh output directory:

~~~bash
python3 -I -B -S tools/current_runtime/ordinary_f32_optim_adam_capacity_r46_v1/rebuild.py \
  --output build/adam-capacity-r46
~~~

The command validates and restores the exact published parent namespace and runs its source verifier. It applies the full function replacements, reconstructs the original 82 source files and 14 client files in reverse, checks all existing ABIs, owners, typed imports and module edges, and freshly compiles all 64 units. The executable, all 64 object files, all 65 process records and complete linker request must match LOCK.json.

Every original resource limit remains unchanged. No old object is used for the new link. This command does not execute the resulting native runtime or rerun the 96 behavioral observations. LOCAL_VALIDATION.json records an independent execution of this public rebuild entry.

The before, after and new directories contain complete HIA bodies. SOURCE_EQUIVALENCE.json and GENERATOR.js preserve the source derivation; the Python rebuild entry does not execute JavaScript. LOCK.json binds all increment files, complete old/new source inputs, unchanged clients and all expected cold products.

The default runtime is not promoted. Full PyTorch contracts remain native **0/2590**, derivative **0/688**, subsystem **0/17**, overall **HOLD**. This local Adam result is not transferred to a different cumulative image.
