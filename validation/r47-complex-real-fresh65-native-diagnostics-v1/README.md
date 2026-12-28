# Complex-to-real fresh image and native diagnostic results

The exact two-instruction public HIA change was applied to the current c6d8 source, preserving all 28 client files. The unchanged original builder compiled all 64 units and linked a fresh image in 87.390784 seconds; the outer observed 600-second / 4-GiB task completed in 88.703219 seconds. All 65 processes exited zero with complete streams. The fresh image SHA-256 is `9b7dbdf3471026ecd859f199f54bbc70acd11b559ba2396d3f8f6db8258f6121`, size 16,744,448 bytes. All 14 original limits and the 16-MiB image bound are retained.

The original unchanged 16-case complex64/complex128-to-float32 diagnostic then ran through both unchanged clients. Conversion errors fell from eight on the prior 26509ccc image to zero on this image. All 16 initial metadata and output-byte checks passed. The separate diagnostic completed in 1.133387109 seconds.

A second native diagnostic uses the exact frozen original3043 cases 990, 1080 and 2888 and their expected observations. For case990, both clients match float32 output and all three complex64 gradient snapshots, including raw bytes, dtype, shape, strides, leaf/gradient flags and versions 0, 1, 2. The original retain_graph sequence is true, false, false. This diagnostic completed in 3.313044343 seconds.

Three concrete gaps remain: tracked complex leaf value reads still return NativeError7; same-complex copying in case1080 produces correct gradient bytes but versions 0/1/2 instead of 1/2/3; channels-last case2888 still returns NativeError7 during conversion. All original errors are retained in the actual reports.

`build/` includes complete original build/process/product records, the exact changed HIA unit and manifest before/after, composition and all110 source index. `operator/` preserves every original supervision record and observed limits. The two diagnostic directories contain their full programs, bound inputs, frozen examples, original reports and transport terminations. Root checked every included source byte, complete physical HIA inverse, all65 process records and both client bindings. Runtime/image bytes remain at the pinned host paths and are fully read by the build and diagnostic programs.

This is construction and targeted native evidence. Full SOURCE semantic admission, complete machine analysis, complete original3043 comparison, whole graph observation and full Owner capture/replay are separate gates. The complete PyTorch qualifications remain unchanged.
