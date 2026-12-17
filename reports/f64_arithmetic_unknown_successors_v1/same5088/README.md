# Same-type F64 arithmetic: all 5088 cases on exact2504

All 5088 same-type F64 arithmetic cases passed on source
`f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b`
and native image `f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386`.
The fresh actual Torch reference, native observations and independent pure
reader agree on the complete population. The result covers 155,576 frames,
601,692 assertions, 46,048 Owner observations, 769,644 bitwise elements and
8 mapping reads. All four real allocation refusals recovered with the identical
request. The fixed NaN payload/sign checks and original private3/AD refusals
remain enabled.

The separate pure reader checked 56,054 complete files and fully decompressed
20,416 Owner archives containing 14,344,674,304 logical bytes. Complete native
build and private reference installation records match before and after the
actual execution. The 3288-case original prefix and 1800 appended singleton-rank
cases remain intact.

This is the explicit new unknown-command control contract from source commit
`cc2167748374f0c17d0560af4e6cd276ffb27582`: operand 125 is now a defined command,
so only the unknown-control operand becomes 18446744073709551615. Expected
status 4 and all arithmetic, ownership, metadata, reference and resource checks
are unchanged. Previous original-control failures are not reclassified.

The lossless bundle contains all 38 complete primary originals, 61,016,400 bytes
in total, including all five process requests, receipts and complete streams.
Every original is indexed by length and SHA256. The root reader transferred all
175 version-pinned chunks, decoded the complete envelope, restored all originals
and verified their full report/process joins. No original JSON fields are
removed. Per-case raw Owner/request/response files and private installed wheel
members remain separate bound execution inputs; their complete archival is not
claimed by this primary-report bundle.

The same unchanged exporter and restoration tool published with public2541 are
used here. Restore into a new output directory from the repository root:

```sh
python3 -I -S -B tests/f64_arithmetic_unknown_successors_v1/restore_primary_reports.py \
  --index reports/f64_arithmetic_unknown_successors_v1/same5088/qualification-index.json \
  --bundle reports/f64_arithmetic_unknown_successors_v1/same5088/complete-primary-originals.json.gz.base64 \
  --output /fresh/same5088-originals
```

This finite CPU result does not qualify all 35 historical groups, another native
image, the default runtime, or the full PyTorch rewrite.
