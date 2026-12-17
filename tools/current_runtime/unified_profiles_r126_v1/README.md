# Ordered complete-source integration for profiles 3222 and 3227

This producer first runs the unchanged r124 baseline3211 source producer with its entire 614-file byte lock. It then runs the formal F64 rank-N fill3219 source gate against exact3211, reconstructs partial3207 against exact3204, and applies that component's one complete replacement plus three complete additions. The explicit avx2_ha profile finally applies the tanh3136 component against its exact clone3131 predecessor.

The fill3219 bridge deliberately replaces the earlier elementary-fill3132 admission wrapper. Its complete earlier body remains in f64ranknfill3219_previous_u1524_rankn_fill_admit. The preceding complete canonical fallback also remains present. This ordered override is checked independently of the non-overlapping partial and tanh changes.

| Profile | Functions | Canonical replacements | Canonical additions | Complete source bytes |
| --- | ---: | ---: | ---: | ---: |
| baseline | 3222 | 23 | 94 | 10497017 |
| avx2_ha | 3227 | 24 | 99 | 10640117 |

The actual complete-source derivations yielded the following pins, now frozen in component-lock.json:

- baseline3222: 0b06bce4bcfb890d14ef893e47c86393d8ddc5a2cd1e8750db02fd12549c26fe.
- avx2_ha3227: 629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39.

Run the complete source producer from a fully materialized checkout:

```sh
python3 -I -S -B tools/current_runtime/unified_profiles_r126_v1/compose.py \
  --parent /absolute/path/canonical3128/aggregate.hepta \
  --math-profile baseline \
  --output /new/source/output
```

Omit --parent to reconstruct the canonical source through the unchanged original producer. Use --math-profile avx2_ha to select the existing explicit AVX2 reference math implementation. No unary-suffix component is included.

The source gate verifies every complete source dependency, every complete component predecessor and result, ordered whole-function inverses, the entire final source inverse to canonical3128, all function SSA and call signatures, production envelopes, and readonly admission closures. It re-reads all source inputs afterward. Generic graph traversal, the existing opcode57 backward, fill stores and Version updates, GC, and Owner audit retain their complete baseline3211 bodies.

Original physical-mode and link-count checks remain active. Materialize the checkout with the exact modes required by its existing source manifests before running the producer. The producer sets umask022 for its newly created outputs; it does not rewrite dependency bytes, modes, or link counts.

Before a profile's whole-source SHA256 has been frozen in component-lock.json, the source producer emits PASS_COMPLETE_SOURCE_DERIVATION_NOT_FROZEN and the paired cold builder rejects that profile. Once the actual whole-source pin is frozen, a fresh source run must reproduce it and report PASS_COMPLETE_JOINT_SOURCE. This distinction does not grant runtime or numerical qualification.

The build.py controller preserves the complete original r124 paired-cold controller under an exact inverse, apart from package/profile labels and an explicit frozen-source requirement. It performs independent cold builds with the same native tools, 16 MiB image bound, original input checks, complete product inventory, and per-product byte/mode equality.

```sh
python3 -I -S -B tools/current_runtime/unified_profiles_r126_v1/build.py \
  --parent /absolute/path/canonical3128/aggregate.hepta \
  --math-profile avx2_ha \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/stack-linker-session \
  --output /new/paired/output
```

Every component and previous image retains its own validation scope. Combined-image numerical and ownership qualification requires actual new runs. Full PyTorch replacement remains open.
