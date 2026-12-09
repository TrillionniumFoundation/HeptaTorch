# Softplus CPU phase checkpoint

The predecessor's actual strict main run failed at case 1473 after 1473 completed rows. A contiguous16-element input contained word `0xc2cff1b4`; native returned `0x00000001` where the pinned AVX2 reference returned `0x00000000`. The exact-zero rule remains unchanged.

## Native source change

The complete candidate with 1020 functions is `241bdef757c0a1c7785c841ec648190a4d8f779bbb18f13231c55051b71234dc`. Four Softplus bodies change and three private mathematics helpers are appended over the retained 1017 source; all 1013 other bodies remain byte-identical. The inverse recovers the complete 1017 parent and the entire original 800 ancestry.

The forward and first-backward loops select the actual TensorIterator vector phase using the existing native phase helper. The backward iterator keeps incoming-gradient-first order. Scalar tails retain the original scalar exp/log1p route; the vector route uses the existing negative SLEEF exp implementation, an explicit positive F32 SLEEF polynomial with ordered exponent scaling, and the observed tiny log1p half-round-double behavior. The zero, infinity and NaN classification rules and finite tolerances do not change.

## Actual completed work

- Twenty production source-corruption controls passed.
- Two independent cold builds completed all 21 units and 44 actual compiler/linker processes. Their full byte comparisons agree on ELF `9d688285bd8f60b52870f136253be18bdc5b034ba9c5dc1a35de02c5348f26a2`.
- A separately labeled read-only reference observation completed 828 intermediate cases and 8608 tiny log1p words, with zero differences from the tested half-round-double hypothesis. It retained all original 11 provenance checks and 12567 installed-member before/after checks. This observation alone did not hold the shared qualification lock, executed no native program, and awards no native qualification.
- Fresh native replay of saved reference cases 1440–1473 completed all 34 cases, including the original failing word. It checked 668 F32 words: 504 finite, 64 NaN classifications, 23 infinities and 77 exact signed-zero checks. Maximum finite absolute error was 5.960464477539063e-8. This is explicitly a saved-reference diagnostic, with no live Torch execution or transfer to the full matrix.

The whole source-projection, controls, two-cold report, complete diagnostic report, all reference observation arrays, and ten jobs' complete original terminal and stdout/stderr files are committed as lossless gzip files. Their original complete lengths and SHA256 values are recorded in the two publication manifests. Raw native frame/Owner artifacts remain in their retained run directories; this report publication does not claim an independent physical readback of those diagnostics.

## Frozen full gates

The full 2984-row main qualifier keeps the complete original case generator and the exact `load`, `compare`, `observe`, `check_result`, and `execute` definitions. Only source/build identity admission and report metadata differ; the complete original qualifier inverse is recorded. The lifecycle and backward-resource gates preserve their original predicates.

The scalar-refusal gate retains all 192 combinations: 12 finite binary64 scalar overflow groups, four shapes, two requires-grad states and single/atomic modes. Each case checks actual reference refusal, native status1, complete Owner rollback, prior root/retained gradient tokens and valid recovery. Its original 192 input rows and nine execution/helper definitions are unchanged in the 1020 derivative.

Full 2984, lifecycle, backward-resource and scalar 192 runtime results remain pending at this checkpoint. Their pre-spawn supervisors and independent physical readers must complete before any bounded qualification is credited. No native declaration, derivative declaration or full PyTorch system contract is marked complete here.

## Retained failures

The first 1020 source seal failed because its physical reader re-imported a module while the original ancestry gate was enforcing the fixed source inventory. The successor copies the original 1017 stable read body; the old projector, contract, failure streams and source manifest remain published. A launch with unknown outcome was fenced without rewriting that historical uncertainty.

The first 34-case diagnostic completed its comparisons but failed while calling the evidence manifest through the wrong helper module. Its actual exit 1 remains retained. A new file and fresh output directory repeat all 34 cases and complete successfully. The initial observation gzip helper's metadata comparison failure also remains in the original supervisor records.
