# Original three-case backward diagnostic on 0c1fc702

The original 7,351-byte probe and frozen cases 990, 1080 and 2888 were executed unchanged with both exact clients. Cases 990 and 1080 completed all 12 backward steps: every backward result and gradient snapshot matched the frozen PyTorch output. Case 1080 now preserves gradient versions 1, 2 and 3; case 990 preserves 0, 1 and 2.

Case 2888 still failed during forward with native status 7 in both roles, so it has no backward observations. Complete request bytes show command 108, target dtype 8, copy 1 and format 2. The retained complete `to_tensor` body rejects source dtype 7 in its half-only format gate before the public copy function. This identifies the first rejection; downstream channels-last behavior still requires a subsequent native run.

The suite controller resumed only the previously unstarted backward probe. Its complete four-edit inverse binds the original failed suite collector and preserves the completed probe16 report without repeating probe16. Original failure and probe16 records are in the preceding actual-v1 package.

Canonical and matching completed 177 and 268 protocol frames respectively; both native children exited zero with clean EOF and empty extra streams. Binary requests and responses are stored as complete base64 transports with original decoded hashes in the reports. The two actual session audits returned true. This package does not provide Owner capture/replay or full SOURCE qualification, and the complete original3043 population remains open.
