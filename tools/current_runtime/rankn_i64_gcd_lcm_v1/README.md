# Native I64 tensor gcd/lcm candidate

This extension adds opcode `60040` to the complete, fixed common2711 runtime. It composes **2719 functions**, preserves every one of the parent's 2710 nondispatcher functions, and retains the complete old dispatcher under an alias. The original `rankn_i64_bitwise_v1` tensor, broadcast, default-layout and Owner paths are derived byte for byte, with two admitted actions and a separate arithmetic kernel.

## Current implementation and evidence

The active `arithmetic.hepta` is the signed-remainder successor. Its SHA-256 is `0479bd57af3a531391ef1d53d1134d86399d1152e8e7d78377122d8b0afe5f93`. It implements Euclid's recurrence using unsigned magnitudes and explicitly restores the dividend's sign on each remainder. This preserves returning negative gcd results caused by signed INT64_MIN arithmetic in the fixed Torch CPU implementation. lcm reproduces signed division, wrapped multiplication and signed absolute-value bits without issuing an overflowing hardware signed division.

The signed successor has now completed a real local cold build: 2719 functions, 52 units, aggregate SHA-256 `c11d8cbfda0cac223ff2a8ef3d9619a05c48e75dedf4d5361a55c4e75aa5aea6` (8,947,332 bytes). Its actual focused Torch and native qualification has passed 135 cases / 270 calls, 588 frames, all inherited numeric/physical Owner predicates, lifetime/refusal/rollback checks and real allocation-failure recovery. The signed ELF SHA-256 is `3bea774445acbdd96e916297f47ee62bdc1a910913d49e10656d190b8ed6f395`. The independent MIN boundary survey has also passed: 37 normal Torch returns matched exactly, 3 actual SIGFPE exits remained separate, and all 20 native input rows passed the original full Owner predicates. The 20 rows contain 19 unique ordered input pairs. Local raw reports and an explicit summary are retained under `tests/rankn_i64_gcd_lcm_v1/evidence/signed-local-*.json`. The independent workflow `.github/workflows/hia-i64-gcd-lcm.yml` is the executable qualification path; its actual run and retained reports determine acceptance. Source presence, successful plan generation and historical compiler evidence do not count as numerical qualification.

The **earlier unsigned-magnitude variant** was actually cold compiled locally: 2719 functions, 52 units, complete source SHA-256 `d942eb5a43ccf8e176ae72bb6da10fa6550cd9bc58ea1f9535cdf6a585f74494`, ELF SHA-256 `05dda441e01b0a82520d2ec64d615937d9d58bcf3e3f8110aef0a148f793256e`. These identities belong only to `evidence/arithmetic-unsigned-cold-v1.hepta`; they do not identify the active signed source or a tested signed executable. The historical observation is retained in the test evidence directory. The old `tests/rankn_i64_gcd_lcm_v1/build-lock.json` is historical and is not consulted by the current binder.

The first full 2561-case actual Torch collection exited **SIGFPE (-8)**. No native tensor numerical qualification completed in that attempt. Its original producer and input route remain present. The focused successor profile excludes INT64_MIN explicitly, while an independent boundary survey runs each MIN operation in its own actual Torch process. Every normal return is compared byte for byte with the native result; upstream SIGFPE cases remain recorded as lacking a numerical oracle result.

## Composition and cold build

The full parent source is fixed at `d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53`. Composition verifies the complete parent byte inverse, exact inherited kernel derivations, unchanged prior functions, unused opcode and unique SSA definitions.

```sh
python3.12 -I -S -B tools/current_runtime/rankn_i64_gcd_lcm_v1/build.py \
  --parent /absolute/common2711-build/aggregate.hepta \
  --output /absolute/new-common2719-build \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16
```

The compiler must hash to `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the image16 linker must hash to `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. Every unit is cold compiled. The build reports say build-only until real execution succeeds.

## Qualification boundaries

The focused CPU I64 scope includes zero and negative values, wrapping lcm multiplication, scalar and rank-N broadcasting, independent/shared/same-handle inputs, noncontiguous default output layout, empty and incompatible shapes, full operand Storage/Version preservation, output independence and lifetime, same-frame chaining, original refusal/rollback cases, and actual allocation failure followed by recovery.

This is not all dtype or device support. CUDA, sparse layouts, non-I64 promotion, public API/out variants and general PyTorch contract acceptance are outside this candidate. An upstream signal is not a successful numerical comparison. No document or generated report from this extension claims that the full PyTorch rewrite is complete.
