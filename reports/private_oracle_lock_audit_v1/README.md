# Existing private-reference lock and read-only scheduling review

The existing lock was read without creating, replacing, truncating or locking it. Its actual device/inode is **2067 / 37374457**; the prefix directory is **2067 / 37355623**. The exact nanosecond metadata remains in [lock-identity.json](lock-identity.json), with full actual process authority in [identity-authority.json](identity-authority.json). H job `1a27b001ae9-10ced-1e434` exited0 with1075 bytes of stdout, empty stderr and complete durable EOF.

[The source audit and protocol](audit.json) permits a future read-only consumer to use the existing inode with `LOCK_SH` only while every cooperating installer, copier or modifier uses `LOCK_EX`. The same open fd and pathname identity must remain bound throughout the lease. Current live jobs were not changed. This audit has not run concurrent Torch processes under shared leases.

## Exact environment and write scope

The frozen supervisor passes only PATH, LANG and LC_ALL. It does not forward an outer cache environment. The six original Half/wide/ReLU producers set AVX2 inside their own process and write to their explicit output directories; their observed expressions, original300-second budgets and private interpreter remain fixed. None of those six calls `pinned_reference_custody.begin`. That separate helper does set a per-output Torchinductor path when actually invoked; the audit does not attribute it to other call paths.

The private verifier reads the complete official wheel and all17482 installed files and rejects bytecode, symlinks, hardlinks and unexplained files. Its CLI writes only the caller's result file. Original Torch observation helpers write blobs and case reports under their caller output. The original custody module also contains real preparation/snapshot writers, listed separately in the audit; those are not read-only consumers.

Every future collection still requires the complete12567 immutable wheel-member check, complete17482-file identity before and after, original11 provenance checks, nonoptimized `-B` child, actual argv/PID and complete supervisor streams. Outputs must be outside the shared prefix. A reader must fail on any changed identity, and a changed call path must be reviewed again.

## Limits of the empirical evidence

Original same-F645088 passed with full private custody unchanged. Its reference phases used `LOCK_EX`; its native and pure phases ran outside that reference lease. Overlap between outer job intervals is not proof that Torch collectors overlapped. This report therefore makes no simultaneous-Torch or independent-cache claim, and adds no original35 cases or runtime qualification.
