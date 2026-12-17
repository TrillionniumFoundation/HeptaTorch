# F64 tanh on the integrated training runtime

This increment replaces the complete `f64ad_precise_tanh_word` body on the exact current 3070-function HIA runtime. The other 3,069 complete functions remain unchanged. The original public-coefficient generator, all its mathematical operations and admission predicates are recovered by a complete source inverse; the existing full SSA/block checker also checks the resulting complete source. Attribution, the original glibc source and its LGPL license are included.

The resulting source is 10,039,892 bytes with SHA256 `38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5`. Two actual cold builds each produced 58 units and 181 identical complete products. The native ELF is 11,526,144 bytes with SHA256 `410862e1bc2301395447ce2bb0500a207d40145d02c9e6726b907afb566f0ece`.

The same native image passed all three unchanged original numerical populations: 92 exp/log/sigmoid/tanh cases, 153 tanh interval/boundary cases and 12 declared infinity/canonical-quiet-NaN cases. They retain the original byte, layout, Version, repeated-backward, gradient-identity and Owner comparisons. All 257 passed, covering 23,901 frames and 47,802 complete Owner endpoints. The existing fixed references and all 11 provenance checks were preserved; no new Torch reference process was run.

`reports/f64_tanh_current3070_v1/qualification.json` binds all source, native and archive identities. Complete cold-build records and original source/cold process reports are retained in that directory. The 481 cold original files, 49 test input files, and all 10,301 native observation files were captured, fully checked for CRC/SHA256/mode, and saved to Library before the next cloud disconnection. Exact Library identifiers are in the save receipts. Independent pure replay and arbitrary/signaling NaN or other MKL numerical-profile acceptance remain outside this execution's scope.

Compose with `python -I -S -B tools/current_runtime/f64_tanh_current3070_v1/compose.py --parent <exact-original3070-source> --output <new-directory>`. The whole original paired builder is retained and can be invoked through `build.py --project <checkout> --parent <exact-original3070-source> --compiler <fixed-stack-compiler> --linker-image16 <fixed-image16-linker> --output <new-directory>`. Numerical reproduction uses the unchanged `tests/f64_unary_numeric92_v1/native.py` with this image's explicit identity and the original references/populations.

The function census identifies this image. Full PyTorch declaration, derivative and subsystem completion is not asserted.
