# Actual F64 leaf AD cold build and original twelve-leaf diagnosis

The candidate compiled successfully with the fixed compiler and image16 linker: **54 fresh units and 55 complete compiler/linker processes**, all exit zero with both stream EOFs and empty stderr. The 62 portable inputs were unchanged. The actual source has 2,805 functions, 9,197,173 bytes and SHA256 `a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd`. Its ELF is 10,612,736 bytes with SHA256 `213e0266f62ec39f68eb1fd527b947762118a5a58e9d681138309a93c2bd1fd2`.

The outer cold process completed in 59.338498 seconds. It retained the complete exact-PID cleanup logic, the actual 900,000,000-byte disk and 2 GiB memory startup checks, 512 MiB running disk and 2 GiB memory reserves, and a 128 MiB output cap with a 120 MiB early boundary. Peak sampled owned RSS was 301,002,752 bytes. All cold source inputs were re-read unchanged. No source or native identity was guessed before compilation.

## All original twelve diagnostic cases

The complete original v3 leaf probe was derived by exactly three replacements: the candidate source SHA, its diagnostic schema, and a source-identity error label. Every original case, expected value, reference hash, ten-field snapshot comparison, mutation projection, rollback predicate, release operation, and resource bound remains unchanged. The complete source inverse is recorded.

| Input dtype | Scalar gaps | Vector gaps | Gapped-layout gaps |
| --- | ---: | ---: | ---: |
| F32 | 0 | 0 | 0 |
| F64 | 0 | 0 | 0 |
| F16 | 10 | 10 | 10 |
| BF16 | 10 | 10 | 10 |

All twelve sessions completed in 10.555323 seconds, with 504 frames and 1,020 complete Owner observations. The Owner CAS retains every raw byte: 361 unique Owners, 566 unique blocks and 704,616,192 cumulative observed bytes. The exact full diagnostic report is retained, including all 60 outstanding Half/BF16 gaps.

For all three F64 geometries, each of the three right-scalar multiplication graphs could backpropagate after the original leaf mutations. The earlier square graphs refused with the actual Saved-version status 6; the square built after the last mutation backpropagated successfully. Direct-leaf backward and repeated accumulation also matched the original actual Torch references, including raw values, shape, strides, offset, dtype, requires-grad flag and gradient Version.

## Qualification boundary

This is a successful cold build and a complete original twelve-case diagnostic. The diagnostic deliberately does not claim complete AD Owner semantic validation or the entire forty-eight-case gate. It still records the original Half/BF16 failures. It uses the exact previous primary actual-reference bytes; no new H Torch capture is claimed.

A full thirteen-build admission and new actual-reference gate for negation, saved-constant mutation, retain-grad, parent-first release, every bounded geometry, numerical edge cases and allocation rollback are separate pending work. No full PyTorch completion is claimed.

The original source-only failures and their precise corrections remain in the preceding evidence directories. The raw cold and diagnostic trees remain on the execution host; these text receipts do not by themselves claim full raw checkpoint Library custody.
