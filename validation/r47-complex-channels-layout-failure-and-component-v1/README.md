# Multi-channel complex channels-last: original failure and bounded HIA fix

The original e09 executable accepted `.to(complex128, copy=True, memory_format=channels_last)` for both C=1 and C=2, but for C=2, both clients rejected raw export and all three backward calls with status 7. The fixed original case 2888 has C=1 and still passed. The two added case IDs 9910001 and 9910002 are explicitly derived analytic probes using the frozen case's exact values and gradients; they do not replace or enlarge the original 3043-case population.

All 402 original wire frames were read and checked against their complete frame indexes. Both transports exited 0 with clean EOF; both post-release audits returned true. The failure is observable in the original report and 14 error frames.

The candidate changes only the complete `normalization_cast_layout_valid_r46_v1` body, adding six instructions and no calls or blocks. It retains parent ordering/validity, exact shape, dense layout and canonical NCHW channels-last strides, adding parent dtype 7/8 to the existing 5/6 branch. It does not admit dtype 13.

The complete before/after predicate, unchanged full is_dense, is_contiguous and shape_equal bodies ran on 1,624 synthetic descriptors. All 1,624 pairs matched the independent layout oracle; five results changed. All 15 corrupted-body controls were detected. Actual execution: 10.171153654984664 wall seconds, 9.485055511 CPU seconds, exit 0, original 60 CPU / 90 wall seconds / 2 GiB POSIX limits.

This is a synthetic descriptor component, with address/read/parent-validity boundaries declared in the controller. It does not qualify numeric results, Owner state, full SOURCE or full PyTorch. Original full rewrite qualification remains unchanged. A fresh 64 compile + 1 link build with unchanged 14 original limits was frozen and started separately; its outcome is not claimed here.
