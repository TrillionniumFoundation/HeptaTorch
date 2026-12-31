# HIA Owner journal descriptor page cache v12

The actual HIA change replaces only the descriptor transfer region of `owner_inspect_journal_transfer`. The whole Owner source is 54,448 bytes, SHA-256 `2bbe1bdbe774acc0f1ea1d6804f9758c1d2ff42b8184ebf8352dbe68baaf1a0a`. The complete before/after source and inverse are retained. Header-word handling, the v10 reply/scratch bulk copies, original query guards and other Owner functions retain their prior implementation.

Within a 256-slot page, the candidate reuses the physical descriptor address and adds the original 672-byte stride. It resolves each new page again. It caches only when the remaining logical span cannot wrap or change its high address tag, the physical span cannot wrap, every remaining word fits the buffer, and the physical span begins above the page tables and storage-translation count. Otherwise it resolves every descriptor through the original helpers. Additional malformed/metadata-alias guard diagnostics remain a separate follow-up.

## Actual execution and complete original bytes

The original local model and build completed before an execution-host replacement. The original 248,225-byte build report was recovered exactly and verified against its original SHA-256. The first wire session lost its terminal and original streams and remains **unknown**. That historical outcome has not been rewritten.

A new independent execution restored the exact sources and repeated the original budgets:

- The original v11 52-case model was recomputed; its complete proof is byte-identical to the original 1,632,463-byte proof.
- The new v12 run passed all original 52 entry/cut cases, seven header cases, all 96 truncated prefixes, both original mutants, and the maximum 65,535-descriptor / 256-page journal model. Its complete 1,625,407-byte proof has SHA-256 `a56091a3a3b55d465f84d722d835bfc9cf0938333e13e890c88963c2fa153102`.
- The changed Owner unit was actually compiled and all 64 objects were linked, reusing the other 63 pinned original objects. The actual image is 16,777,216 bytes, SHA-256 `bc824faca1e8792e3761e384e2605847bbd532602f2bfc9f035798f2d7c3e423`. It exactly reaches the original 16 MiB cap. The full 64-object stack calculation gives a 467,920-byte longest path and 472,016-byte stack requirement. All 14 original limits remain unchanged.
- The original 112 copy-wire inputs, two rounds and both images produced 448 actual native processes and 215,640 frames. Every full response matched the original capture. The new worker completed in 293.7216 seconds and the outer controller in 294.0260 seconds, under the unchanged 330/420-second budgets and 4 GiB address-space bound.

The complete build/model custody contains all 12 members / 55,908,218 original bytes in 14 lossless parts. The full wire custody contains all 1,464 members / 57,432,924 original bytes, including all 448 stdout/stderr pairs, original inputs, complete sample records and terminal reports. Every part is created and read back in Git byte-for-byte. Local packers also decoded every member and alias against the actual files.

The source model counts rose from 2,753,284 to 3,426,046 interpreted steps; these primitive-cut counts are not native timing. In the actual full copy-wire diagnostic, aggregate child CPU was 140.000753 seconds for the baseline and 141.743545 seconds for the candidate. This run does not demonstrate a speedup. The separate bounded original3043 prefix contains 11,812 archived frames and reaches 425 nodes; the 3,887-node value belongs to the complete original batch and is not a measured prefix endpoint.

## Qualification boundary

This remains an independent candidate. It has not replaced canonical current110. The diagnostic reuses 63 objects and therefore does not establish fresh65. Complete historical SOURCE, original32, matching3043 and canonical3043 qualifications remain pending. The new successful wire execution does not change the old interrupted wire outcome. All 17 full subsystem contracts remain open.
