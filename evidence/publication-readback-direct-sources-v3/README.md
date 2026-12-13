# Direct source publication readback

Original readback135b1 rejected the direct physical source plan because the old controller only supported copied package payloads. The accepted publication commit was retained.

Version3 preserves every complete byte, SHA256, Git object, full-tree, remote reference and isolated-index check. It adds an explicit full pinned manifest for direct source paths, including physical mode. Every physical leaf must appear exactly once in a package or direct source manifest. The corrected original readback1360e succeeded for commit17817001975a8637a82572f88b468f630512aa62:211 leaves and226 Git processes. The main HEAD and index were unchanged; original135b1 remains failed.

This tool provides publication verification, with no tensor or numerical qualification.
