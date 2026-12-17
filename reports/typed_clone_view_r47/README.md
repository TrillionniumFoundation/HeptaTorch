# Native HIA mixed-layout correction, revision 47

The special empty/two-expanded-axis view VJP now accepts a completely validated dense nonoverlapping base. For a nonempty expanded view it searches the bounded logical coordinates using the existing checked rank-N address helper, finds the selected physical address, and stores the reduced value at that coordinate in the new contiguous gradient. Empty views return the already-zeroed gradient. The original reverse-axis Half/BFloat16 pair reductions, their rounding, and the sum/store blocks are unchanged.

Only `cloneview2748_special_view_vjp` differs from the exact v11 runtime. All 2,773 other HIA functions are byte-identical; replacing this complete function recovers all 9,193,587 original bytes. The new source is 9,195,082 bytes with SHA-256 `2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8`.

## Actual results on the exact v12 image

Both independent cold builds exited0 and all 166 products in 53 units match. ELF SHA-256: `669f3b39b9f904d38fc01f445054775892145e9e2407433b692cb12270c73b73`.

- Original100 chain matrix: actual exit0, **100/100 PASS**. Complete original JSON: 4,976,611 bytes, SHA-256 `1643953dc260619a1ca9df1a8ee13588eca4cd0c4a204be7c8223e5b1fc05a86`.
- New mixed-layout28 matrix: actual exit0, **28/28 PASS**. Complete original JSON: 1,686,828 bytes, SHA-256 `578a180809381ee36b44191d748f060e5f3130bda58563c878c46ffdb7233e0b`.

Both complete JSON reports are included as gzip/base64 with their full compressed/original identities. These are complete original reports, not only passing-row extracts. The drivers only changed the explicitly pinned source identity relative to v11; the mixed28 driver's original executor change supplying the view offset is separately inverted. All numerical recipes, requests and Owner/release assertions remain fixed.

The former v11 mixed28 failure (28 first-backward status9 failures) remains in revision46. No prior native qualification is transferred to this image.

The new sibling/fork24 normal-API test source is also frozen here. Its original desktop launch has an unresolved transport outcome; this checkpoint does not claim a branch24 pass. A separately bound cloud successor is being prepared against this exact v12 image.

The runtime scope remains Half/BFloat16, ranks5–64, fully validated dense nonoverlapping clone bases bounded by256 elements, views bounded by4096 elements, and the stated four-element two-expanded-axis special reduction. Higher-order AD, full requires-grad semantics, all operator overloads, devices and full PyTorch subsystem replacement remain open. The global rewrite gate remains HOLD.
