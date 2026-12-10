# Actual SELU1083 and same-view24 qualification records

Both results belong only to HIA source c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214,
1083 functions, and actual ELF 672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289.
The original two independent cold receipts are checked by the producers and replayed
by the pure readers. No qualification is transferred to 1102, another operator or another image.

## SELU

The unique job 1a26054a65d-10ced-44ba succeeded with exit 0, complete durable EOF, no
timeout and no stderr. The complete producer and pure reader passed 2,680 main
cases, 1,344 first backwards, 1,232 direct-leaf cases, 26 lifecycle cases and the actual
forward allocation-refusal/recovery test. There were 170 native processes,
45,630 request/response frames and 15,492 physical Owner files. The pure reader
consumed every original request, response and Owner byte and replayed the
original main, lifecycle and resource predicates. Its 339,774 word comparisons had
maximum finite absolute/relative errors 0; NaN classes, infinity signs, signed zeros,
metadata, aliasing and lifetime gates were not weakened.

Full installed reference custody was recomputed: all 11 provenance checks,
12,567 members / 751,277,549 bytes, official wheel and mapped Torch libraries.
The reader itself executed neither native nor Torch. It reuses original predicates;
it does not claim an independent reimplementation of every comparator.

## Same-view24

The original 24 actual cases passed on this same 1083 image. The independent
post-execution pure chain 1a260496e8b-10ced-43aa succeeded with exit 0 and complete
EOF. It replayed 6 cases each for LogSigmoid, Softsign, Tanhshrink and Mish:
1,971 total frames and 297 physical Owner files, including full original predicates.
The frozen reader is d83c98381b8a39f61b1ed8cfe54d4b8cade17bdf1a5f5ae45ecea9032f852331.
An unrelated metadata observer failure in the larger mixed dependency is not
reclassified by these results; no original 24 native process was rerun for this reader.

## Archive boundary

The complete-reports.tar.xz contains every selected report at full byte length,
including the complete SELU 6.38 MB native report, original two-cold admission,
actual-case rows, process receipts, reference metadata and the complete four
same-view pure reports. Archive-members.json lists every exact relative path,
SHA256, byte size, mode and original host source. Every member was restored into
a separate regular single-link file and compared byte for byte.

This report archive does not include the raw native request/response streams,
compressed raw Owner snapshots, all per-case expected tensors, complete captured
source closure, or the official wheel. Those immutable execution artifacts remain
at their original host paths; this batch does not claim that their raw bytes have
been uploaded to Git. The reports record actual physical verification performed
against those artifacts. The bounded results are not full PyTorch replacement.
