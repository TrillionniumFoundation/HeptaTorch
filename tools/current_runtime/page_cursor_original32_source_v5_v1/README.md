# Original32 caller with stable source reads

The original32 executor and its complete 32-case plan remain byte-identical to the prepared SOURCE-v5 versions. The new caller runs that original executor once after genuine SOURCE evidence is bound. Its stable reader compares nine file-identity fields before and after each full read, then checks the same fields against the final directory entry. Every input is read through descriptor-relative, no-symlink traversal and is checked by full byte length and SHA-256.

The exact caller upgrade is one edit, from 9,529 to 9,642 bytes. Full caller/helper, materializer, request and launch inverses are included. Root independently replayed four complete text inverses and six complete metadata relations, and checked the exact launch argv, stdin and eight inline files.

## Actual materialization

Job `1a2c286b944-49c7-17cbf` exits 0 without timeout, with 310 stdout bytes, empty stderr, both EOFs and complete durable output. It writes and rereads all eight closed control files, parses both Python files and all six JSON documents, verifies the original executor and 9,232-byte plan, and exercises both unbound-entry rejections before any verifier read. The existing canonical plan is reused read-only.

Actual materialization takes 0.033444292 seconds / 0.026744161 CPU seconds under its original 15-second CPU, 30-second alarm, 35-second outer and 512-MiB limits. The original SOURCE record remains bounded by 180 seconds / 2 GiB. The separate future caller has an explicit 900-second CPU, 1,200-second alarm, 1,210-second outer and 2-GiB verification budget.

The actual 32-control execution has not occurred in this materialization. Its requests remain unbound until the genuine positive collector binds the freshly admitted current47 SOURCE and original65 records. The original controls, expected outcomes and complete population are unchanged.
