# Heaviside complete SOURCE report consumer contract repair

## Actual blocker and available evidence

Run 51636344149 at head 174f930fa4f5d8d0f9c269397c388c3a5d91789e had a successful SOURCE job and a native-job failure before either cold build, Torch reference, or native test. The complete retained cold failure and producer stdout show that qualify_two_cold.source_state attempted to read the complete repair/REPORT.json with the process-receipt limit of 4 MiB. The producer reported 5,316,621 bytes, Git identity 60e2df9d9e95e2c8e9635ef241e21269f286112b, SHA256 efca18a9061b597f1f597505a019143ae02c2591814e14072c5ef0a5ad729828.

The original report was INDEX_ONLY. Its body has not been obtained or read in this review. The full failure record, stdout, index lines, and root finding remain fixed inputs. No closed Actions log or archive was requested again.

## Exact repair

The existing workflow contract already declares 64 MiB for complete selected reports; its complete report reader uses that same limit. Both qualify_two_cold.source_state and workflow_support.native_admission now use that explicitly bound role. The complete report is still read, hashed, decoded, recomputed, and compared, including its exact producer stdout identity.

The unchanged producer uses the original generic 32 MiB custody readback when writing its report. This patch does not change that producer limit. The observed 5,316,621-byte report fits it. Other 4 MiB process/build receipts and 32 MiB generic custody reads retain their original code and limits.

A typed size helper accepts only an exact nonnegative int no larger than the existing 64 MiB report contract. Fourteen SOURCE checks exercise five accepted size descriptors, seven rejected types/ranges, one complete current-report read, and the actual old 4 MiB read on the same current report. Descriptor checks are not presented as physical 64 MiB fixture tests. When the current report exceeds 4 MiB the old read must reject with its exact original error; when it fits, the old read must return identical full bytes.

All fourteen results are included in the existing first workflow-summary console role. The original SOURCE 29 roles, native 181 roles, relative order, and shared 2 MiB console budget remain unchanged. Full outputs and failure retention remain in place.

## Binding and preflight

The candidate replaces eight existing operational files. Six program/workflow routes have eighteen complete forward/inverse literal groups; two JSON routes have eight full-field operations. The runtime remains 175 files and 94 Python modules, now totaling 9,578,301 bytes. The cold closure remains 129 files and 61 Python modules, totaling 6,548,976 bytes. Both current checkouts contain 177 paths and both retained checkouts contain 68.

The standalone preflight and both complete inline copies use the same final input pin and the corrected 9,578,301-byte sum. The HIA, client modules, SOURCE models and populations, original 183 plus additional 52 native cases, all fourteen compiler limits, all phase deadlines, and all retry policies are unchanged.

## Review and remaining qualification

review_entry.js exposes runHeavisideSourceReportBoundReview(IO, H). It reads the complete fixed review program and input, replays all derivations and contracts, canonicalizes the entire result, and compares it byte for byte and by all three identities with review-result.json.

The sealed hosted replay passed 765 checks over 196 whole input versions totaling 12,713,946 bytes. The original 2,227,036-byte wheel identity was reconstructed from all four fixed physical parts and checked as a whole. The eight replacement before-images were checked against commit e3509296f44d118ffeec419713c686dbce1d7f8b, tree fb0182e78a52587ef9f124c154c94e59689afc10; this audit namespace was absent there.

The new SOURCE checks and repaired native path have not yet run under CPython or HIA. This package grants no Torch or native numerical qualification. Root must perform its publication lease check and publish the complete batch; this author wrote only immutable blobs and did not change a ref or start a job.
