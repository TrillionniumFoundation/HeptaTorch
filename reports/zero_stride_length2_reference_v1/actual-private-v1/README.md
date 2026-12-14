# Actual private length-two boundary reference and integer model

**PASS: complete private custody, every recorded observation, per-lane raw replay, and the independent integer model. This record does not qualify native opcode 215.**

## Exact population and numerical findings

There are 1,360 ordered raw-word pairs per dtype, Half and BFloat16. Each runs 11 rank-five layouts: zero axis 3/4, groups 1/8/16/17, contiguous/step-two/expanded seeds, and a nonzero view offset. This is 29,920 actual VJPs, 413,440 reduced lanes and 829,600 whole-gradient words, including every untouched base zero. Base elements always cover the view's logical element count. Every input's storage bytes, metadata and version remain unchanged.

The original 24 typed-view recipes and reference records are unchanged. These finite boundary cases do not prove all raw-word pairs or all admitted geometries.

Every complete gradient matches the independent integer candidate, with zero mismatches:

* Half selects the first NaN input, retains its sign and payload, and sets the quiet bit. Examples: 7e01+7e55→7e01; reversed inputs→7e55; 7c01+7d55→7e01; reversed inputs→7f55.
* Opposite infinities in either order yield Half fe00. BFloat16 NaN results, including opposite infinities, are positive 7fc0.
* Both dtypes produce positive zero for -0+-0.
* Finite inputs match exact integer addition rounded first to binary32 and then to the destination format, both nearest-even. The model uses no Python floating-point arithmetic, Torch conversion or HIA numerical helper.
* The actual gradient has no differences across these 11 layouts. Every actual VJP equals the direct typed sum.

The separately observed conversion expressions have different NaN behavior. In this fixed installation, explicit Half-to-Float32 conversion can produce 7fffffff in scalar/tail lanes. Ordinary Float32-to-BFloat16 conversion produces ffff for recorded NaNs, while direct typed reduction produces 7fc0. Pointwise Float32 addition selects the second NaN for recorded vector cases; the typed length-two reduction selects the first. These alternate expressions are not the VJP oracle.

## Full private custody

The existing exclusive strict-oracle.lock covers installation-before, confined private interpreter probe, actual reference, and installation-after. The unchanged original verifier checks all 12,567 wheel members / 751,277,549 member bytes and all 17,472 installed files, including 4,904 copied Python/support files. The two complete installation reports are identical. Every stage actually exited 0 with complete stdout/stderr EOF, empty stderr and no forced cleanup. The reference is fixed private Torch 2.15.0+cpu, AVX2, one computation thread.

The complete observation stream is 182,408,746 bytes, SHA256:
208dfcdb9c87cd149151846b10c8fd3c57942334d20f2b99c1a1b44cb7806bff

## Retained reader failure and explicit correction

The first newly written reader actually failed on an invalid assumption that all explicitly widened Float32 seed lanes have identical NaN words. Its exit-1 receipt and entire 806-byte stderr remain in the archive. The seven frozen reference producer files were not edited.

A separate reader applies two precisely counted, fully invertible substitutions: remove that uniform-widening assertion and use each lane's recorded widened source words for NaN classification. All other original functions, including complete custody verification, remain unchanged; the complete original-source inverse is checked. Every original raw 16-bit input, result-population, state-preservation and custody check is retained. The corrected reader and custody-bound model both actually exited 0.

Use tests/zero_stride_length2_projection_v1/read_record.py with --collection and --output. Then run tests/zero_stride_length2_projection_v1/compare.py with --collection, --custody-analysis pointing to that complete reader output, and --output. Run both with /usr/bin/python3.12 -I -S -B. The original frozen reader is retained as evidence of the invalid assumption, and is not the current entry point.

An unused read-only intermediate helper whose launch outcome remained unknown contributed no acceptance result.

## Complete durable evidence

Reference producer: fb529d120c8fd1766785da170b708fd69c59f566.
Integer model: 67c1b82a5aa0ec998b6cae33212987b3b59a4d26.
Per-lane reader: 3ad06fba87614bcd73d839683d2c30896fa8f05e.

Actual collection job: 1a2753f7068-10ced-19e40.
Retained initial reader failure: 1a2754e418b-10ced-19f6a.
Successful corrected reader and qualified model: 1a275513894-10ced-19fa2.

The archive contains all 42 original files plus their complete manifest: the whole 182 MB observation stream, full analysis, both model records, all producer bytes, every inner process receipt and stream, both installation reports, and outer SDK records including the failure. The 42 files total 201,718,839 uncompressed bytes.

Archive bytes: 4,043,736.
Archive SHA256: 021c561a7e9f739f1e3abc6964b7da2a9f4f68e6d178274983742014cfea532b.
Git blob: 0451a59592ac2fe4c90bcac0dbbd13e8d3842cdb, independently computed on desktop and matched after upload.

No raw observation or failed reader record was sampled away. Native opcode 215 execution is a separate next gate.
