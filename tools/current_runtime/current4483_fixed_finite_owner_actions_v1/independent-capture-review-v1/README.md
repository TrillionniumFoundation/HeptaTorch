# Independent capture review

This is an independently executed check of the complete frozen capture v4 source. It does not execute capture.main(), the Owner runner/model, systemd, a compiler, or a native program.

Actual result: 94 metadata fixtures (one valid synthetic role chain and 93 rejected mutations), 19 synthetic cgroup observations, and eight failure EOF-expression cases passed. Missing cgroup control files while the directory still exists are rejected. Directory absence is accepted only after explicit lstat FileNotFoundError. A retired manager requires that absence. Request identity, all argv elements, exact resource budgets, wait success and both EOF flags, empty stderr, final stdout report pin and all nine physical fields are bound. Malformed or mismatched metadata is rejected.

The source agent accepted two findings from this review: restrict push paths to the fixed TRIGGER.json, and compute failure-path EOF fields from the actual same-unit wait/EOF booleans rather than the existence of WAIT JSON. The reviewed final workflow is 8ddf9f172541ea7d3163713959f2343f84db06fa; capture is 3b1e3e7ba84091b03e4b85b3db54a2b48950b211. Their complete lengths and SHA256 pins are in INPUTS.json and the report.

To reproduce, retrieve the capture Git blob without changing it, write a JSON cache wrapper {"git_blob_sha":"3b1e3e7ba84091b03e4b85b3db54a2b48950b211","content":<entire UTF-8 source>}, then run CHECK_CAPTURE_HELPERS.py with --capture-cache <wrapper> --output <new report>. The reviewed source is parsed but only the two named pure function definitions are compiled. The result includes the complete helper bodies, synthetic baseline inputs, and all fixture outcomes. No actual CI result or SOURCE/Core/native/runtime qualification is claimed.
