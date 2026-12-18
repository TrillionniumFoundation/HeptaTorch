# Nested complete single-binding execution

This record adds an independently named execution to the source-only runtime at
`95f6053da5b032291a477ef52a132abff278112f`. It leaves every original cold,
source, reader, failed pair, and earlier single-binding result intact.

The complete 48-file source deployment is an observed success: durable job
`1a28b29a9b1-774e-6677` exited 0 with complete 295-byte stdout and empty stderr.
Its complete 50,244-byte report has SHA256
`bf1d26f63cac979e12a18ca28732cecaee522f389934a8e240eaeba924281600`.
Every file in that report was compared to the complete fixed local input lock.

The new single-A job is `1a28b2ead95-774e-669b`, observed launched, not reused.
At this publication checkpoint its terminal outcome has not been observed.
Its request digest is
`adb9b249eca34500e58302f0b88bb3e0b8577dd28a98f790ddc2da7c059cfa18`.
The outer deadline is 1,320 seconds; the complete unchanged source supervisor
still enforces the original 1,200-second child deadline, 15-second cleanup,
4 GiB address-space limit, one selected CPU and creation mask 022.

The execution wrapper is derived through 13 recorded complete literal edits
from the successful previous single-A wrapper. Its five non-entry helper
functions and the sole original supervisor call have identical ASTs. The
changes identify the new package and result, check all 48 nested files and
their directory population, consume the actual new deployment receipt, and
add observational child user/system CPU counters. No reader predicate or
original numerical assertion is removed.

The first local wrapper-preparation attempt failed because an input-lock row
contains an explicit mode in addition to bytes and SHA256. The execution plan
uses separate exact mode checking and only bytes/SHA256 in its hash record.
That failed preparer, partial basis output and observed traceback are retained.
The v2 preparer explicitly checks mode 0644 and projects the two hash fields;
its complete inverse is retained. It then actually exited 0, with 355-byte
stdout, empty stderr and both EOFs. Neither preparation attempt executes a
reader, compiler, candidate native image, or Torch.

The new full-binding execution must compare all 288,169,229 output bytes with
the pre-existing original A report, after locking its independent path, inode,
mode and complete hash. This checkpoint does not claim that comparison has
completed. It confers no pair, profile, compiler, native or numerical result.
