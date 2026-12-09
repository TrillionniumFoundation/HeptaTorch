# Additional 512 ELU finite-input cases

This portion records 512 additional actual native forward/backward cases on the original frozen ELU994 source 05fb69d8...97cfe4d and ELF 1f67b44c...7b2611. The complete report files contain the full identities.

The fixed Torch 2.15.0 CPU/AVX2 reference captured 2,048 cases. Its first 1,536 declarations and every observed reference byte were checked against the previously published reference. The new native gate executes indices 1,536 through 2,047: 512 cases of length 257, 131,584 lanes, and 4,112 distinct finite negative input words across eight binary64 alpha words, two input strides, and contiguous/broadcast cotangents.

All 512 forwards and 512 backwards passed. Sixteen actual children produced 9,520 public frames. The separate reader reused the frozen numerical assertions and independently checked the request/response envelopes through EOF, all 4,825 physical owner snapshots (3,372,091,776 decoded bytes), the 413 executed input paths, two fresh cold builds with all 21 objects, and the entire 5,310-file execution directory. It did not implement an independent ELU floating-point algorithm.

This publication contains complete selected source, derivation, report, and authoritative terminal/stream files. The full raw execution directory and reference captures remain at the exact remote paths in publication-scope.json; they are not included as a complete archive here. complete_raw_uploaded and complete_archive_verified remain false. The original native/source capsule and full source ancestry were published in commit d2ac8bd35808e9a4e054064bfad9362c1ff3ad44, and this run's entire source-admission report is byte-identical to that completed portion.

This selected finite-input gate does not qualify broader layouts or lifetime scenarios. The later overlap-layout failure on this original image remains a separate failed execution; no result is transferred to the operand-order successor image. The original 1,536-case implementation and its reference are unchanged.
