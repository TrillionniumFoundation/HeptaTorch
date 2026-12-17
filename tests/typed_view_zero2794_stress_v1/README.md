# Actual zero-axis2803 reduction-order counterexample

The new 120-case stress reference was actually collected with pinned Torch 2.15.0+cpu, commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2, one intra-op thread and one inter-op thread. The supervisor and both reference/native children were restricted to one CPU by actual process affinity. This is a finite diagnostic, with the original three complete loaded Torch member checks; it does not claim a new census of the entire installed Torch environment.

The native candidate was the actually cold-built 2,803-function source 1f4b6091d11357827fc08a5d2d50da41eb735693830039b7aa46af4d3f7e6734 and ELF 15c7cba8aa6a3b40fd2617940d8069926c57b444ba932922fc3d4392a0b7e687. The entire original native artifact reader admitted all 54 objects and 55 actual compiler/link processes before and after the diagnostic. The complete current source was recomposed from the exact 2,794-function parent and compared with the saved source admission. Every cold-build file and producer file remained unchanged.

## Failure

The first two native cases, Half with zero-stride extents 3 and 4, passed all original lifecycle, whole Owner, Version, old-gradient, clear, and reclamation checks. The third case failed at its first backward, after 12 native frames:

- Base shape [2], dtype Half, direct view shape [5], stride [0], storage offset 1; one retained clone.
- First seed words: 0x7bff, 0x0400, 0xfbff, 0x0400, 0x0400.
- These encode [65504, 2^-14, -65504, 2^-14, 2^-14].
- Actual Torch leaf gradient bytes: 00000004, meaning [0, 2^-14], Version 1.
- Actual HIA leaf gradient bytes: 00000008, meaning [0, 2^-13], Version 1.

counterexample.json independently reconstructs the actual failed gradient from the saved complete Owner bytes and records its full descriptor, Tensor, Storage, and Version rows. The original native assertion is unchanged. This is a real numerical mismatch, with native protocol execution and Owner observation completed; it is not a source-only finding or harness decode failure.

The generated stress population has 100 finite geometry cases covering both dtypes, ranks 1 through 4, every zero-axis position, extents 3, 4, 5, 7, and 17, nonunit trailing dimensions, permuted/gapped remaining strides, offset views, and view numel greater than base count. The other 20 cases contain Inf, cancelling Inf, NaN payload/order, and finite overflow seeds. Every reference case was actually captured. Native execution stopped at the first mismatch: 2 passed, 1 failed, 117 not executed. Those 117 cases have no native result.

## Source custody and replay

zero_axis120.py is a reversible derivation of the complete original inline_view216_v4.py diagnostic. source-inverse.json records all exact replacements and reconstructs the entire original source byte for byte. Only the declared population, reference seed/leaf data, and population labels/counts change; all original native numerical, Version, whole Owner, retained-gradient, and final object-table assertions remain present.

The source/ directory contains the complete original protocol, Owner, and pinned-reference helpers. The native directory contains every actual request, response, child terminal, event, and full compressed Owner snapshot from the completed and failed cases. The reference and processes directories contain the complete fresh Torch report and full supervisor child streams and terminal records. No failed record has been overwritten.

To exercise a successor ELF with the identical fixture and original native assertions, use a new output directory and preserve this existing reference:

```sh
python -I -S -B zero_axis120.py --mode native \
  --binary "$HT_SUCCESSOR_ELF" --reference reference/report.json \
  --output "$HT_NEW_STRESS_OUTPUT"
```

That command alone is a diagnostic. Admission of a different successor's complete cold build must be performed separately; the 2803 artifact proof cannot be transferred to it.
