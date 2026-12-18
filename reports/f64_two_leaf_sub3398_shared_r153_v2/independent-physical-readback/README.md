# Independent complete sub36 physical readback

This package independently decodes the completed F64 subtraction population for source
8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d and native
feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819. It performs no native,
Torch, numerical-kernel, or original replay-engine execution.

## Actual completed result

The independent reader exited 0. It read every byte and recorded mode of all 3,288
archive files (108,697,571 bytes), checked their complete gzip/tar representation,
decompressed every one of 849 complete Owner images (554,150,736 logical bytes)
with LZMA CRC and exact EOF, and reread every original artifact unchanged.

For all 36 cases it joined 6,987 complete request/response frames to their captured
pre/post Owner images, preserved original process identities and EOF/finish records,
and checked all 19,275 Owner reads and 1,280 recorded mapping reads. Every one of
1,486 original observation records was reconstructed from physical bytes, including
657,048 descriptor words and all eight complete live object tables.

All 114 fixed-reference events were joined to 942 physical F64 snapshots, including
every physical/logical numeric byte, shape, stride, offset, complete storage extent,
Version, both subtraction parent edges, gradient incarnation, and recorded public
parent lifetime. All 317 observed descriptor identities were checked reclaimed in
the complete final Owner; only exact descriptor-page support objects remained.

All 72 original individual result byte strings match their aggregate rows and
the whole manifest. Native and pure reports retain their four original explicit
execution-mode differences; every other complete typed JSON value is identical,
including 906,691 exact integers and 7,822 values above binary64 exact integer range.

## Original fixed reference custody

The reader checks the complete original 12,636,109-byte custody image, not a
projection or summary: all 17,467 historical private-file records, 12,567 official
wheel-to-installed comparisons, and 499 source-file records. Both original before
and after custody files bind to that exact image. The original actual reference
PID, full argv, private interpreter path, termination and all eleven recorded
reference predicates are preserved.

This is an independent readback of archived custody records. It does not rescan a
current private installation or recreate historical files. It does not independently
rederive the public is_view property; the unchanged original full gate retains that
predicate. Endpoint equality is not used to infer interior-frame family invariance.

## Reproduction and complete artifacts

The complete outputs archive retains all 39 original result files, including every
per-case frame, observation and reference-event join. No result was shortened.
Run the checked-in restore_outputs.py with --directory set to this report directory
and --output set to a fresh directory to reconstruct every byte and original mode.
The restoration reader validates every part, whole base64, gzip, tar, full manifest
and every restored output, then rereads all transport inputs.

The original complete 3,288-file artifact package is archived at commit
e74a7aff3ab7a4dbed1d670b1d2be3ea1f15d03e, portable index blob
d11e7945595f0ce7fbc77e7111ac158a8a5899bf. The complete fixed actual reference is blob
a8be549b23e0b7796be0439505c716ab43225ea9. The independent exact-integer report join is
commit 5c15776cc27b164dddbbf81e0cea389d34c4d6b8. Complete custody is reproducible
from reports/int64_matmul3397_r151_v1/lossless-complete-r153-v1 at commit
64d859610a2e6cb0d2b177c955cfe6ad1676327f.

The complete frozen execution config records the physical input paths used for this
actual run. For a relocated reproduction, supply a new explicit config containing
the same input identities and reader code pins and a fresh output path; preserve
the original actual config. The config SHA is a required CLI argument.

The unchanged independent decoder also reproduced the already-preserved old case18
failure: all physical fields match the original record, and Version 1 differs from
the fixed reference Version 0. Its actual diagnostic input producer was never
executed; only its immutable compressed data literal was decoded.

This result is scoped to the exact 36-case source/image pair above. It transfers no
qualification to 3399 or any other image, expands no rank/layout/resource contract,
and does not claim a complete PyTorch rewrite.

